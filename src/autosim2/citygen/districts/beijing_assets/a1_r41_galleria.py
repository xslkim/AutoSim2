"""Hongda side of Rongjing station. Interior fit-out is an estimate.

Use the R10 stair and the R24 short projecting bay as built. All measurements
are in the pre-R20 station frame, with positive d towards Hongda Middle Rd.
The two returns, the flight and the landings share their existing glazing.
"""
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r10_side import _Elevation
from .a1_r15_station import (
    BLUE, DARK, FWD, GALLERY, LIGHT, NICKEL, PANES, RECESS, RIGHT, SHELL,
    ST_BRG, ST_CENTER,
)

_BODY = "r41_gal_interior"
_CLEAR = "r41_gal_vision"
_TOE = "r41_gal_frit"
_CAP = "r41_gal_transom"
_END = "r41_gal_return"
_SPAN = "r41_gal_girder"
_FASCIA = "r41_gal_aluminium"
_INSET = "r41_gal_recess"
_LIGHT = "r41_gal_diffuser"
_FLIGHT = ((-40.63, 8.37), (-26.11, 8.37), (-13.49, .824), (-9.14, .824))
_BOX = ((-49.96, 7.593), (-43.458, 7.593))


def _materials(mats):
    # ArchGlass adds its own angle-dependent opacity. Keep just one sheet per
    # bay, preserving the uneven IGU normal and the reflection at grazing angles.
    for name, rgb, alpha, rough, metal, spec in (
        (_CLEAR, [.625, .725, .758], .167, .077, .165, .646),
        (_END, [.612, .709, .758], .189, .089, .178, .684),
        (_TOE, [.613, .684, .721], .289, .162, .211, .712),
        (_CAP, [.593, .686, .722], .314, .132, .244, .719),
    ):
        mats[name] = dict(mats[GALLERY], base_color=rgb, opacity=alpha,
                          metallic=metal, roughness=rough, specular=spec)
    for name, rgb, rough, metal in (
        (_SPAN, [.254, .295, .322], .409, .346),
        (_FASCIA, [.716, .722, .710], .302, .463),
        (_INSET, [.398, .445, .464], .611, .075),
    ):
        mats[name] = dict(mats[BLUE], base_color=rgb, roughness=rough,
                          metallic=metal, specular=.479)
    mats[_LIGHT] = dict(mats[LIGHT], base_color=[.976, .963, .91],
                        emissive_color=[1., .955, .852], emissive_strength=1.62)


def _station_obj(root, spec):
    """Preserve all indices, normals and UVs, including the R34 skylights."""
    obj = (root/spec["obj_path"]).read_text(encoding="utf8")
    head, *blocks = obj.split("\nusemtl ")
    groups = dict(b.split("\n", 1) for b in blocks)
    if len(groups) != len(blocks) or list(groups) != spec["materials"]:
        raise ValueError("Unexpected station section order")
    positions = head.split("\nv ", 1)[1].split("\nvt ", 1)[0]
    xyz = np.fromstring(positions.replace("\nv ", " "), sep=" ").reshape(-1, 3)*.01
    xy = xyz[:, :2]-ST_CENTER
    local = np.column_stack((xy@FWD, -xy@RIGHT, xyz[:, 2]))
    return head, groups, local


def _triangles(raw, local):
    # MeshBuilder emits one v/vt/vn triplet per corner, in centimetres.
    rows = raw.strip().splitlines()
    ids = np.fromstring(raw[2:].replace("\nf ", " ").replace("/", " "),
                        sep=" ", dtype=np.int32).reshape(len(rows), 3, 3)
    return rows, local[ids[:, :, 0]-1]


def _write(root, spec, head, groups):
    rel = f"meshes/{spec['id']}_r41_gal.obj"
    output = head+"".join(f"\nusemtl {k}\n{v.rstrip()}" for k, v in groups.items() if v)
    (root/rel).write_text(output+"\n", encoding="utf8")
    spec.update(obj_path=rel, materials=[k for k, v in groups.items() if v])


def _glass(root, spec):
    head, groups, local = _station_obj(root, spec)
    rows, faces = _triangles(groups[GALLERY], local)
    split = {key: [] for key in (GALLERY, _CLEAR, _END, _TOE, _CAP)}
    for row, tri in zip(rows, faces):
        u, d, z = tri.mean(0)
        target = GALLERY
        if d > 11.0 and (-49.961 < u < -43.457 or -40.631 < u < -9.139):
            short = u < -42.
            level = 7.593 if short else np.interp(u, *zip(*_FLIGHT))
            h = 4.727 if short else 5.617
            if z-level < 1.368:
                target = _TOE
            elif z-level > h-1.28:
                target = _CAP
            else:
                target = _END if np.ptp(tri[:, 0]) < .0001 else _CLEAR
        split[target].append(row)
    counts = {k: len(v) for k, v in split.items() if k != GALLERY}
    if counts != {_CLEAR: 72, _END: 16, _TOE: 88, _CAP: 88}:
        raise ValueError(f"Unexpected glazed bays {counts}")
    groups.update({k: "\n".join(v) for k, v in split.items()})
    _write(root, spec, head, groups)
    return counts


def _open_bay(root, spec):
    """Remove only the seven opaque R24 inserts across the short landing.

    Do not cut the original wall at d=10.941..11.016, floor or stair. Each
    old insert is a five-sided box. Require all ten triangles in each bay.
    """
    head, groups, local = _station_obj(root, spec)
    hits = np.zeros(7, dtype=int)
    for key in (RECESS, "r24_window_reveal"):
        rows, faces = _triangles(groups[key], local)
        keep = []
        for row, tri in zip(rows, faces):
            i = int(np.floor((tri[:, 0].mean()+49.96)*7/6.502))
            if 0 <= i < 7 and (key == RECESS) == (i in (2, 5)):
                a = -49.96+i*6.502/7
                low = np.array([a+.017, 12.291, 8.982])
                high = np.array([a+6.502/7-.017, 12.346, 11.21])
                if np.minimum(abs(tri-low), abs(tri-high)).max() < .00002:
                    hits[i] += 1
                    continue
            keep.append(row)
        groups[key] = "\n".join(keep)
    if any(hits != 10):
        raise ValueError(f"R24 landing panel geometry changed {hits}")
    _write(root, spec, head, groups)


def _run(path, a, b):
    x, z = zip(*path)
    return [(a, np.interp(a, x, z)), *((u, h) for u, h in path if a < u < b),
            (b, np.interp(b, x, z))]


def _fit(f, path, height, bays):
    # Front transfer beam hangs below the R15 cross-members. Supporting
    # posts land in the sill zone, clear of the original 1.357 m tread.
    start, stop = path[0][0]+.09, path[-1][0]-.09
    line = _run(path, start, stop)
    band = f.band
    beam = height-1.77
    band(line, 13.059, 13.307, beam, .041, _FASCIA)
    band(line, 13.128, 13.198, beam+.041, .247, _SPAN)
    band(line, 13.059, 13.307, beam+.288, .049, NICKEL)
    band(line, 11.581, 11.734, beam+.032, .261, _SPAN)
    band(line, 11.534, 11.773, beam-.006, .038, _FASCIA)
    # Rounded grip on the pre-existing square rail. Stay outside the glass
    # line and retain continuous returns at the two stair knuckles.
    for (x, z), (y, t) in zip(line, line[1:]):
        f.tube((x, 12.997, z+1.524), (y, 12.997, t+1.524), .039, _FASCIA)
    # Split dark inner lining by actual back pilasters. This leaves the
    # mid-depth space free, including through the entire projecting bay.
    for ((a, z), (b, t)), count in zip(zip(path, path[1:]), bays):
        span = (b-a)/count
        for i in range(count):
            x, y = a+i*span, a+(i+1)*span
            rear = _run(path, x+.051, y-.051)
            band(rear, 11.014, 11.062, .702, beam-.766, _INSET if i%4 != 2 else _SPAN)
            band(rear, 11.062, 11.123, beam-.353, .076, NICKEL)
            band(rear, 11.062, 11.083, .765, .111, _SPAN)
            if i%3 == 1:
                # Recessed housing and luminous underside, a metre back
                # from the external glass. No extra scene or point lights.
                tray = _run(path, x-.29, y+.29)
                band(tray, 12.224, 12.539, height-1.529, .102, _SPAN)
                band(_run(path, x-.253, y+.253), 12.252, 12.511,
                     height-1.588, .059, _LIGHT)
            if i%3 == 0:
                # Web plates connect the existing roof tray to the girder.
                tie = _run(path, max(start, x+.114), x+.242)
                band(tie, 11.659, 13.161, beam+.105, .212, _SPAN)
                band(tie, 11.667, 13.153, beam+.072, .033, NICKEL)
                band(tie, 13.11, 13.188, beam+.331, .377, _SPAN)
        for j in range(0, count, 3):
            _post(f, path, max(a+span*j, start+.079), beam)
    _post(f, path, stop-.079, beam)


def _post(f, path, x, beam):
    stanchion = _run(path, x-.058, x+.058)
    base = _run(path, x-.078, x+.078)
    # Keep the foot outside the stringer at d=13.049 and stop the post at
    # the underside of its cap. Otherwise their co-planar faces overlap.
    f.band(base, 13.052, 13.165, .246, .127, _SPAN)
    f.band(stanchion, 13.055, 13.153, .373, beam-.172-.373, _SPAN)
    f.band(stanchion, 13.153, 13.163, .403, beam-.607, NICKEL)
    f.band(base, 13.05, 13.223, beam-.172, .172, _FASCIA)


def _stringer(f):
    # The real R10 treads are hidden by the solid side skirt from street
    # level. Expose the stepped edge of its outer steel carrier using the
    # same 44 nosing stations. No extra passenger steps or false landing.
    rake = _FLIGHT[1:3]
    f.band(rake, 13.034, 13.049, .246, .529, _SPAN)
    f.band(rake, 13.049, 13.123, .304, .048, NICKEL)
    f.band(rake, 13.034, 13.117, .882, .046, _FASCIA)
    pitch, rise = 12.62/44., 7.546/44.
    for i in range(44):
        x, z = -26.11+i*pitch, 8.37-i*rise
        y = x+pitch
        f.box(x+.002, y-.002, 13.049, 13.079, z+.387, z+.626, _INSET, True)
        f.box(x+.002, y-.002, 13.049, 13.105, z+.626, z+.666, _FASCIA, True)
        f.box(y-.026, y-.002, 13.079, 13.105, z+.463, z+.626, NICKEL, True)
    # End shoes and removable lower skirts for the level sections.
    for a, b, z, count in ((-40.54, -26.11, 8.37, 9), (-13.49, -9.23, .824, 3),
                            (-49.87, -43.548, 7.593, 5)):
        for i in range(count):
            x, y = a+i*(b-a)/count, a+(i+1)*(b-a)/count
            f.box(x+.014, y-.014, 13.034, 13.049, z+.267, z+.836,
                  _FASCIA if i in (0, count-1) else _INSET, True)
            f.box(x+.046, y-.046, 13.049, 13.054, z+.772, z+.791, DARK, True)


def finish_galleria(scene, folder):
    """Update two station-local OBJ paths and add one opaque, aligned actor."""
    if scene.get("r41_gal"):
        return
    root = Path(folder)
    specs = {s["id"]: s for s in scene["custom_meshes"]}
    actor = next(p for p in scene["landmarks"] if p["mesh_id"] == SHELL)
    if _BODY in specs:
        raise ValueError("Duplicate gallery fit-out")
    _materials(scene["materials"])
    panes = _glass(root, specs[PANES])
    _open_bay(root, specs[SHELL])
    mesh = MeshBuilder(_BODY)
    facade = _Elevation(mesh, *ST_CENTER, ST_BRG, FWD, RIGHT)
    _fit(facade, _FLIGHT, 5.617, (13, 12, 4))
    _fit(facade, _BOX, 4.727, (7,))
    _stringer(facade)
    rel = f"meshes/{_BODY}.obj"
    if len(mesh.materials_used) > 60 or set(mesh.materials_used)-scene["materials"].keys():
        raise ValueError("Invalid gallery materials")
    mesh.export_obj(root/rel)
    scene["custom_meshes"].append(dict(id=_BODY, category="prop", source="generated",
                                       obj_path=rel, materials=mesh.materials_used))
    scene["props"].append(dict(actor, id=_BODY, category="props", mesh_id=_BODY,
                               material=_SPAN, material_overrides={}, cast_shadow=True,
                               source="generated", tags=["R41", "Hongda", "gallery"]))
    for key, names in (("r41_meshes", (SHELL, PANES, _BODY)),
                       ("nanite_meshes", (_BODY,)), ("r09_import_normals", (_BODY,))):
        ids = scene.setdefault(key, [])
        ids.extend(m for m in names if m not in ids)
    scene["r41_gal"] = dict(pane_triangles=panes, removed_panels=7,
                            treads_retained=44, interior_triangles=mesh.triangle_count)
