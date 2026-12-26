"""A1 rear skyline, a visual reconstruction rather than a surveyed building.

P01 puts the narrow silver blade almost over the station lettering. In P06
the lower left blade clears the shoulder while the nearer mall tower moves
far to the right. P02a and P04a bound the group on opposite sides. Projecting
the R17 parcels into StreetFront and NorthRoad identifies the former white
T3 at Rongjing (102,224), not the white towers on the other side of Hongda.
The rear wing, floor count and unseen roof profile are design inferences.
Inspect StreetFront, NorthRoad, Crossing and a P06-like oblique from (184,-8)
at eye 2.35 m, bearing 192.2 degrees, pitch +7 degrees, horizontal FOV 70.
"""
from math import cos, hypot, pi, radians, sin
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, ST_BRG, _line_point

_ID = "R19_A1Crown"
_BLUE, _DARK, _SKY = "r19_blue_slab", "r19_blue_return", "r19_blue_sky"
_EDGE, _FIN = "r13_hans_seam", "r12_satin"


def _without_t3(raw):
    """Trim exported flat-shaded MeshBuilder triangles, including their vt/vn.

    The two source OBJs use one vertex and UV per corner, one normal per
    triangle. Preserve face/material order even for non-contiguous groups.
    Abort on unexpected ownership or layout instead of cutting another lot.
    """
    head, *groups = raw.replace(b"\r\n", b"\n").split(b"\nusemtl ")
    hdr, body = head.split(b"\nv ", 1)
    vs, rest = body.split(b"\nvt ", 1)
    ts, ns = rest.split(b"\nvn ", 1)
    xyz = np.fromstring(vs.replace(b"\nv ", b" "), sep=" ").reshape(-1, 3, 3)/100.
    origin = _line_point(RJ_ORIGIN, RJ_BRG, 102., 224.)
    a = radians(ST_BRG)
    local = (xyz[:, :, :2]-origin) @ np.array([[sin(a), cos(a)], [cos(a), -sin(a)]])
    inside = (abs(local[:, :, 0]) < 17.99) & (abs(local[:, :, 1]) < 15.99)
    remove = inside.all(axis=1)
    if (not remove.any() or (inside.any(axis=1) != remove).any()
            or not 95.9 < xyz[remove, :, 2].max() < 99.3):
        raise ValueError("Unexpected R19 tower bounds, check the T3 parcel before export")
    keep = ~remove
    remap = np.cumsum(keep)
    parts = [hdr]
    for key, src, n in ((b"\nv ", vs, 3), (b"\nvt ", ts, 3), (b"\nvn ", ns, 1)):
        rows = src.split(key)
        if len(rows) != n*len(keep):
            raise ValueError("Expected unshared T3 face attributes")
        parts.append(key)
        parts.append(key.join(row for i, row in enumerate(rows) if keep[i//n]))
    for block in groups:
        mat, _, tris = block.partition(b"\nf ")
        f = np.fromstring(tris.replace(b"\nf ", b" ").replace(b"/", b" "),
                          dtype=np.int64, sep=" ").reshape(-1, 3, 3)
        idx = f[:, 0, 2]-1
        expected = idx[:, None]*3 + (1, 2, 3)
        if (not np.array_equal(f[:, :, 0], expected) or
                not np.array_equal(f[:, :, 1], expected) or
                not (f[:, :, 2] == idx[:, None]+1).all()):
            raise ValueError("Unexpected OBJ indexing in R19 tower removal")
        ids = remap[idx[keep[idx]]]
        if len(ids):
            parts.append(b"\nusemtl "+mat)
            parts.append(b"".join(
                b"\nf %d/%d/%d %d/%d/%d %d/%d/%d" %
                (j-2, j-2, i, j-1, j-1, i, j, j, i) for i, j in zip(ids, ids*3)))
    return b"".join(parts)+b"\n", int(remove.sum())


def _pt(x, y, z):
    # Looking into the southbound station, screen right is decreasing RJ s.
    return (*_line_point(RJ_ORIGIN, RJ_BRG, -x, y), z)


def _box(mb, x, y, z, width, depth, height, mat):
    mb.add_box(*_pt(x, y, z), width, depth, height, mat, bearing_deg=RJ_BRG,
               bottom=True, uv_scale_m=3.85)


def _wing(mb, x, y, w, depth, height, floors, phase):
    """Continuous curved head, cool glass and the return behind the blade."""
    main, shoulder = phase == 0, phase == 2
    radius = 2.45 if main else 1.72
    base = 7.2
    # The plane of each floor stays level. Only the spandrel above the last
    # occupied floor rises towards the leading corner of the tower.
    step = (height-4.65-base)/floors
    cap = base+floors*step
    cx, cy = x+w/2, y+depth/2
    _box(mb, cx, cy, -.063, w+.78, depth+1., base+.063, "window_dark_glass")
    _box(mb, cx, cy, base-.41, w+.98, depth+1.22, .41, _FIN)

    def roof(u, v):
        back = (v-y)/depth
        side = (u-x)/w
        return height-(2.78 if main else 1.94)*back**2-.84*side**1.65

    # Traverse the rounded footprint counterclockwise in (-s,r). Subdivide
    # the long faces too so the coping follows a smooth shallow arc.
    outline = []
    for i, (dx, dy) in enumerate(((radius, radius), (w-radius, radius),
                                   (w-radius, depth-radius), (radius, depth-radius))):
        for j in range(7):
            a = pi+(i+j/6)*pi/2
            outline.append((x+dx+radius*cos(a), y+dy+radius*sin(a)))
    ring = []
    for i, (p, q) in enumerate(zip(outline, outline[1:]+outline[:1])):
        n = 12 if i % 7 == 6 else 1
        for j in range(n):
            u = max(x, p[0]+(q[0]-p[0])*j/n)
            v = max(y, p[1]+(q[1]-p[1])*j/n)
            ring.append((u, v, roof(u, v)))
    cursor = phase*.235
    for p, q in zip(ring, ring[1:]+ring[:1]):
        u, v, h = p
        U, V, H = q
        length = hypot(U-u, V-v)
        shade = (V-v)/length < -.3
        mat = _DARK if shade else (_SKY if shoulder else _BLUE)
        end = cursor+length/(24*1.44*4)

        def skin(z1, z2, top1, top2, material):
            def uv(t, z):
                return t, ((z-base)/step+phase*4)/32
            mb.add_quad(_pt(u, v, z1), _pt(U, V, z2), _pt(U, V, top2), _pt(u, v, top1),
                        material, uvs=(uv(cursor,z1), uv(end,z2), uv(end,top2), uv(cursor,top1)))

        skin(base, base, cap-3*step, cap-3*step, mat)
        skin(cap-3*step, cap-3*step, cap, cap, mat if shade else _SKY)
        skin(cap, cap, h-.17, H-.17, _DARK if shade else _BLUE)
        skin(h-.17, H-.17, h, H, _FIN)
        mb.add_triangle(_pt(cx, cy, cap+.32), _pt(*p), _pt(*q), "concrete_dark")
        cursor = end

    # Thin horizontal joints stop at the corner radii. The shadowed return
    # is deliberately quieter than the strip of projecting solar blades.
    for i in range(1, floors+1):
        z = base+i*step
        _box(mb, cx, y-.038, z-.107, w-2*radius+.1, .116, .148, _EDGE)
        _box(mb, x-.038, cy, z-.11, .116, depth-2*radius+.1, .151, _EDGE)
        _box(mb, x+w+.038, cy, z-.094, .116, depth-2*radius+.1, .135, _FIN)
        if i % 4 == 0:
            _box(mb, cx, y-.068, z+.04, w-2*radius, .162, .075, _FIN)
    if shoulder:
        return
    # Single narrow pale return, a dark reveal and a ventilated leading
    # edge, with no bright horizontal frame across the crown.
    blade = x+radius+1.31
    top = roof(blade, y)-.32
    _box(mb, blade+.62, y-.19, base, 2.54, .47, top-base, _EDGE)
    _box(mb, blade, y-.41, base, 1.77 if main else 1.31, .31, top-base,
         "metal_silver_clad")
    _box(mb, blade-.52, y-.58, base, .094, .10, top-base, "office_facade_light")
    for j in range(1, floors):
        _box(mb, blade, y-.576, base+j*step, 1.72 if main else 1.3, .049, .065, _FIN)
    louvre_w = 4.48 if main else 3.44
    lx = x+w-radius-louvre_w/2
    for j in range(1, floors*4):
        _box(mb, lx, y-.245, base+j*step/4, louvre_w, .54, .114, _FIN)
    for side in (-1, 1):
        _box(mb, lx+side*(louvre_w*.5-.10), y-.088, base, .092, .21, cap-base, _EDGE)


def _build():
    mb = MeshBuilder(_ID)
    # These three volumes form one linked plan. The two narrow expansion
    # joints are recessed behind the glass and clear the flanking rail line.
    _wing(mb, -111., 207.5, 23.5, 28., 96.6, 22, 0)
    _wing(mb, -129.5, 224.5, 17.5, 20.7, 83.2, 18, 1)
    _wing(mb, -86.5, 212., 10.75, 21., 84.3, 19, 2)
    _box(mb, -111.5, 230., -.06, 1.28, 5.8, 76.6, _EDGE)
    _box(mb, -87., 223., -.06, 1.28, 15., 80.4, _EDGE)
    return mb


def finish_crown(scene, folder):
    """Replace T3 and its R18 accessories in new files, keeping both actors."""
    refs = {item["id"]: item for item in scene["custom_meshes"]}
    if _ID in refs:
        return
    root = Path(folder)
    mb = _build()
    mats = scene["materials"]
    source = mats["bj_tower_gr_darkglass"]
    for name, tint, rough, spec in (
            (_BLUE, [.54, .85, 1.18], .185, .45),
            (_DARK, [.24, .39, .59], .245, .32),
            (_SKY, [.86, 1.23, 1.54], .162, .55)):
        mats[name] = dict(source, texture_tint_linear=tint, roughness=rough,
                          metallic=.26, specular=spec)
    missing = set(mb.materials_used)-mats.keys()
    if missing:
        raise ValueError(f"Missing crown materials: {sorted(missing)}")
    removed = {}
    for key in ("beijing_etown_buildings", "R18_Skyline"):
        if key not in refs and key == "R18_Skyline":
            continue
        row = refs[key]
        path = f"meshes/{key}_r19.obj"
        data, removed[key] = _without_t3((root/row["obj_path"]).read_bytes())
        (root/path).write_bytes(data)
        row["obj_path"] = path
    path = f"meshes/{_ID}.obj"
    mb.export_obj(root/path)
    scene["custom_meshes"].append(dict(id=_ID, obj_path=path, category="building",
                                       source="generated", materials=mb.materials_used))
    actor = next(a for a in scene["buildings"] if a.get("mesh_id") == "beijing_etown_buildings")
    scene["buildings"].append(dict(actor, id=_ID, mesh_id=_ID, source="generated",
                                   material_overrides={}, tags=["A1_crown", "backdrop"]))
    for field in ("r19_meshes", "r09_import_normals", "nanite_meshes"):
        ids = scene.setdefault(field, [])
        for key in (*removed, _ID):
            if key not in ids:
                ids.append(key)
    scene["r19_crown"] = dict(removed_triangles=removed, location_rj_m=[102., 224.],
                              diagnostic_views=["StreetFront", "NorthRoad", "Crossing"],
                              inferred=["wing_depth", "floor_count", "roof_profile"])
