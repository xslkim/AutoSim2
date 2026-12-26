"""Real depth in the three setback office bays and the podium's glazed step.

The direct and oblique street views distinguish the setback group from the
nearer signed tower. The occupied room layouts are inferences. No image is
projected onto the glass. Retain the existing curved ends, weather fins,
service cores, floor datums and all three roof profiles.
"""
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r19_crown as crown
from . import a1_r51_pierglass as pier
from .a1_r09_storefront import _Face
from .a1_r13_mall import GLASS, _panel, _retain, _xy
from .a1_r29_portrait import _compact
from .roads_streetscape import RJ_BRG, RJ_ORIGIN

_SKIN = "R62_CrownGlass"
_BASIS = (np.asarray([_xy(1., 0.), _xy(0., 1.)])-RJ_ORIGIN).T
# Left/right measured along the existing Rongjing axis, from R36's
# straight-to-radius tangencies. The sloping mechanical crown stays opaque.
_FACES = ((89.95, 108.55, 207.5, 93.70, 22, 13),
          (113.72, 127.78, 224.5, 75.45, 18, 10),
          (76.62, 84.78, 212., 81.20, 19, 6))
_DEPTH = 1.94
_SHADOW, _WALL, _FLOOR = "r62_depth", "r62_partition", "r62_slab"
_SHADE, _TAN, _RIM = "r62_blind", "r62_linen", "r62_edge"
_COLD = ("r62_tinted", "r62_neutral", "r62_silver", "r62_spandrel")
_CLEAR = ("r62_shop", "r62_clear", "r62_smoke")


def _materials(scene):
    mats = scene["materials"]
    for name, color, metal, rough in (
        (_SHADOW, [.118, .166, .208], .02, .692),
        (_WALL, [.398, .449, .468], .046, .564),
        (_FLOOR, [.242, .309, .372], .304, .432),
        (_SHADE, [.692, .709, .691], .026, .658),
        (_TAN, [.617, .577, .489], .024, .719),
        (_RIM, [.284, .339, .385], .541, .294),
    ):
        mats[name] = dict(mats[pier._SILL], base_color=color, metallic=metal,
                          roughness=rough, emissive_color=[0.]*3, emissive_strength=0.)

    # Reuse existing IGU deflection normals, with one UV island per pane.
    # Keep the filmed glass reflective even where a shade is lowered.
    for name, i, tint, alpha, metal, rough in (
        (_COLD[0], 0, [.364, .533, .668], .513, .467, .129),
        (_COLD[1], 2, [.397, .562, .679], .462, .443, .113),
        (_COLD[2], 1, [.443, .596, .698], .476, .476, .104),
        (_COLD[3], 3, [.359, .491, .591], .538, .406, .166),
        (_CLEAR[0], 2, [.508, .625, .694], .416, .429, .083),
        (_CLEAR[1], 1, [.565, .659, .704], .378, .452, .071),
        (_CLEAR[2], 0, [.436, .562, .659], .446, .428, .097),
    ):
        mats[name] = dict(mats[pier._GLASS[i]], base_color=tint, opacity=alpha,
                          metallic=metal, roughness=rough, specular=.556)


def _open(mb):
    """Select only the 12 straight strips per wing below the crown seam."""
    points = np.asarray(mb._verts)
    local = (points[:, :2]-RJ_ORIGIN)@_BASIS
    counts = np.zeros(3, int)
    for key in (crown._BLUE, crown._SKY):
        faces = mb._faces_by_mat[key]
        idx = np.asarray(faces)[:, :, 0]-1
        s, r = local[idx].transpose(2, 0, 1)
        top = points[idx, 2].max(1)
        keep = np.ones(len(idx), bool)
        for i, (a, b, line, cap, _, _) in enumerate(_FACES):
            sel = ((abs(r-line).max(1) < .0001) & (s.min(1) > a-.0001)
                   & (s.max(1) < b+.0001) & (top < cap+.0001))
            keep &= ~sel
            counts[i] += int(sel.sum())
        mb._faces_by_mat[key] = [f for f, k in zip(faces, keep) if k]
    if not (counts == 48).all():
        raise ValueError("R36 office wings no longer fit the interior grid")
    return int(counts.sum())


def _offices(solid, glass):
    rng = Random(620224)
    shades = rooms = panes = 0
    for wing, (a, b, line, cap, floors, bays) in enumerate(_FACES):
        f = _Face(solid, _xy, RJ_BRG, line)
        g = _Face(glass, _xy, RJ_BRG, line)
        step, pitch, mid = (cap-7.2)/floors, (b-a)/bays, .5*(a+b)
        # Floor slabs close the recess up to the retained curved ends.
        f.box(mid, _DEPTH+.04, 7.2, b-a, .08, cap-7.2, _SHADOW, True)
        for x in (a+.024, b-.024):
            f.box(x, _DEPTH*.5-.018, 7.2, .048, _DEPTH+.036, cap-7.2, _FLOOR, True)
        for i in range(1, bays):
            f.box(a+i*pitch, .058, 7.2, .049, .168, cap-7.2, _RIM, True)
        for j in range(floors):
            z = 7.2+j*step
            # One continuous transom and slab return per floor, not
            # independent window-sized blocks sharing internal faces.
            top = z+step
            f.box(mid, 1.027, top-.323, b-a-.096, 1.84, .323, _WALL, True)
            f.box(mid, .159, z, b-a-.096, .122, .581, _FLOOR, True)
            f.box(mid, .036, z+.575, b-a-.096, .124, .047, _RIM, True)
            start = 0
            while start < bays:
                end = min(bays, start+rng.choice((2, 3, 3, 4, 5, 6)))
                if end == bays-1:
                    end = bays
                # Partitions follow leases, not a second independent grid.
                rooms += 1
                if start:
                    f.box(a+start*pitch, 1.141, z, .104, 1.609, step-.323, _WALL, True)
                if rng.random() < .47:
                    left, right = a+start*pitch+.083, a+end*pitch-.083
                    f.box((left+right)/2, 1.834, z+1.347, right-left, .078,
                          step-1.886, _WALL if rng.random() < .75 else _TAN, True)
                drop = rng.choice((0., 0., 0., .46, .97, 1.22, 1.88, 2.45))
                cloth = _TAN if rng.random() < .23 else _SHADE
                variant = rng.choice((0, 0, 1, 1, 1, 2, 2) if wing == 2 else (0, 0, 1, 1, 1, 2))
                for i in range(start, end):
                    x = a+(i+.5)*pitch
                    style = variant if rng.random() > .147 else rng.randrange(3)
                    _panel(g, x, 0., z, pitch, .60, _COLD[3])
                    _panel(g, x, 0., z+.60, pitch, step-.60, _COLD[style])
                    panes += 2
                    if drop:
                        h = drop*(rng.uniform(.41, 1.) if rng.random() < .16 else 1.)
                        lo = top-.318-h
                        f.box(x, .281, lo, pitch-.137, .025, h, cloth, True)
                        f.box(x, .278, lo-.043, pitch-.12, .05, .043, _RIM, True)
                        shades += 1
                start = end
    return panes, rooms, shades


def _recess(mb):
    """Replace two backing walls with an L-shaped suite within the same skin."""
    p = np.asarray(mb._verts)
    s, r = ((p[:, :2]-RJ_ORIGIN)@_BASIS).T
    for key, count in ((pier.SEAM, 4), (pier._SILL, 72)):
        faces = mb._faces_by_mat[key]
        idx = np.asarray(faces)[:, :, 0]-1
        if key == pier.SEAM:
            cut = ((np.ptp(p[idx, 2], axis=1) > 16.28)
                   & ((abs(s[idx]-103.456).max(1) < .0001)
                      | (abs(r[idx]-77.314).max(1) < .0001)))
        else:
            # Preserve the inner 8-bay stub, where the old wall is shallow.
            cut = s[idx].min(1) > 94.147
        if int(cut.sum()) != count:
            raise ValueError(f"Unexpected R51 backing {key}: {cut.sum()}")
        mb._faces_by_mat[key] = [f for f, k in zip(faces, cut) if not k]

    # Existing box top and bottom span this notch. Trace the backing as
    # one continuous contour. All horizontal segments face the street.
    last = pier._TURN-.04
    ring = ((83.5, 77.314), (94.148, 77.314), (94.148, 79.32),
            (101.45, 79.32), (101.45, last), (103.456, last), (103.456, 153.56))
    for i, ((a, r), (b, t)) in enumerate(zip(ring, ring[1:])):
        f = _Face(mb, _xy, RJ_BRG, a if b == a else r, b == a)
        x, y = (r, t) if b == a else (a, b)
        mat = (pier.SEAM, _WALL, _SHADOW, _SHADOW, _WALL, pier.SEAM)[i]
        _panel(f, .5*(x+y), 0., 4.423, y-x, 16.283, mat)

    for z, height in ((4.461, .415), (10.418, .559), (15.515, .55), (20.258, .426)):
        for a, b, r in ((94.148, 101.45, 79.32), (101.45, 103.636, last)):
            mb.add_box(*_xy(.5*(a+b), .5*(77.143+r)), z, b-a, r-77.143, height,
                       _WALL, bearing_deg=RJ_BRG, bottom=True)

    # Varied lease widths, hanging baffles and wall returns behind the
    # existing window-sized roller blinds and perimeter shadow boxes.
    for side, line, start, end, divisions in (
        (False, 76.929, 94.148, 103.82, 7), (True, 103.841, 76.961, last, 12)
    ):
        f = _Face(mb, _xy, RJ_BRG, line, side)
        pitch = (end-start)/divisions
        for j, (z, top) in enumerate(((4.876, 10.418), (10.977, 15.515), (16.065, 20.258))):
            divs = (((3,), (2, 4), (4,)), ((3, 8), (4, 7, 10), (5, 9)))[side][j]
            for i in divs:
                x = start+pitch*i
                f.box(x, 1.366, z, .145, 2.03, top-z, _WALL, True)
                f.box(x, .349, z+.009, .163, .036, top-z-.02, _RIM, True)
            # Shallow soffit and one bank of tilted timber fins in selected
            # rooms. Keep the corner itself open between the two views.
            i = (5, 6, 7)[j] if side else (1, 3, 1)[j]
            x = start+pitch*i
            f.box(x, 1.203, top-.187, pitch*1.88, .938, .182, _FLOOR, True)
            if j != int(side):
                for n in range(7):
                    t = x+(n-3)*.218
                    mb.add_box(*f.at(t, .819), z+.086, .066, .203, top-z-.282, _TAN,
                               bearing_deg=f.bearing+21., bottom=True)
            else:
                f.box(x, 1.841, z+.433, pitch*1.75, .105, top-z-.701, _WALL, True)


def _recoat(mb):
    """Separate only the 12 plus 7 IGU runs of the glazed step."""
    p = np.asarray(mb._verts)
    s, r = ((p[:, :2]-RJ_ORIGIN)@_BASIS).T
    count = 0
    for i, key in enumerate(pier._GLASS):
        faces = mb._faces_by_mat[key]
        idx = np.asarray(faces)[:, :, 0]-1
        hit = ((abs(s[idx]-103.841).max(1) < .0001)
               | (abs(r[idx]-76.929).max(1) < .0001))
        mb._faces_by_mat[key] = [f for f, k in zip(faces, hit) if not k]
        mb._faces_by_mat.setdefault(_CLEAR[(0, 1, 1, 2, 0)[i]], []).extend(
            f for f, k in zip(faces, hit) if k)
        count += int(hit.sum())
    if count != 380:
        raise ValueError("R51 glazing break moved")
    return count//2


def finish_shopglass(scene, folder):
    """Preserve all other buildings and the original commercial sign."""
    if scene.get("r62_shopglass"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if _SKIN in specs or any(c["id"] == "TowerLight" for c in scene["cameras"]):
        raise ValueError("R62 office ID already in use")
    _materials(scene)
    tower, retail, corner = [MeshBuilder(k) for k in (crown._ID, pier.wing.NAME, GLASS)]
    for mb in (tower, retail, corner):
        _retain(mb, (root/specs[mb.name]["obj_path"]).read_text("utf8"), Counter())
    old = _open(tower)
    outer = MeshBuilder(_SKIN)
    panes, offices, shades = _offices(tower, outer)
    _recess(retail)
    panels = _recoat(corner)
    src = next(p for p in scene["props"] if p.get("mesh_id") == GLASS)
    scene["props"].append(dict(src, id=_SKIN, mesh_id=_SKIN, cast_shadow=False))
    specs[_SKIN] = dict(specs[GLASS], id=_SKIN)
    scene["custom_meshes"].append(specs[_SKIN])
    for mesh in (tower, retail, corner, outer):
        slots = mesh.materials_used
        clear = mesh in (corner, outer)
        if (mesh.name in scene["nanite_meshes"]) == clear or not 0 < len(slots) <= 64:
            raise ValueError("Invalid office mesh routing")
        if any(scene["materials"][k]["translucent_glass"] != clear or
               not mesh._faces_by_mat[k] for k in slots):
            raise ValueError("Unexpected material split on "+mesh.name)
        if not clear:
            _compact(mesh)
        path = f"meshes/{mesh.name}_r62_office.obj"
        mesh.export_obj(root/path)
        specs[mesh.name].update(materials=slots, obj_path=path)
        scene.setdefault("r62_meshes", []).append(mesh.name)
    view = next(c for c in scene["cameras"] if c["id"] == "UnderRail")
    scene["cameras"].append(dict(view, id="TowerLight", focus_id=crown._ID,
        position_en_m=[*_xy(137.62, 6.49), 0.], height_above_surface_m=2.31,
        bearing_deg=164.4, pitch_deg=11.8, hfov_deg=56.4,
        description="Oblique across the glazed step to the three setback offices"))
    scene["r62_shopglass"] = dict(office_panes=panes, office_groups=offices,
        lowered_shades=shades, office_depth_m=_DEPTH, replaced_front_triangles=old,
        shop_corner_panes=panels, shop_depth_m=2.391, new_actor=_SKIN)
