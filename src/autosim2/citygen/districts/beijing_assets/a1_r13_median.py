"""Rongjing approach dividers and sign hardware, inferred from S01–08.

All geometry is procedural. Distances are in the existing Rongjing (s, r)
frame. The driving lanes, their paint and the Hongda crossing are unchanged.
"""
from __future__ import annotations

from math import cos, pi, sin, tau
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r07_barriers import barrier
from .roads_streetscape import INT_HONGDA_S, INT_RONGHUA_S, RJ_BRG, RJ_ORIGIN, _line_point
from .street_life import _add_tube_3d


_START = INT_RONGHUA_S + 20.2 + 9.
_END = INT_HONGDA_S - 15.2 - 9.
_GOLD, _STONE, _PAINT = "r13_champagne", "r13_sandstone", "r13_ochre"
_WHITE, _SILVER, _DARK = "guardrail_white", "metal_silver_clad", "metal_dark"


def _xy(s, r=0.):
    return _line_point(RJ_ORIGIN, RJ_BRG, s, r)


def _legacy_vertices():
    """Reproduce exactly the contiguous strip and barrier in roads_streetscape."""
    old = MeshBuilder()
    a, cut, b = map(_xy, (_START, 16., _END))
    old.add_ribbon_strip([a, b], 3.2, .018, .20, "curb_granite")
    old.add_ribbon_strip([a, cut], 2.6, .20, .26, "median_grass", side_material="curb_granite")
    old.add_ribbon_strip([a, cut], 1.25, .26, .68, "foliage_dark", side_material="foliage_green")
    old.add_ribbon_strip([cut, b], 2.94, .20, .209, "sidewalk_paver", uv_scale_m=2.7)
    barrier(old, 16.3, 101.7, -1.18, .209, True)
    return "".join(f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}\n" for x, y, z in old._verts)


def _strip_legacy(data):
    """Compact one MeshBuilder OBJ. Keep the other vertices/UVs/normals verbatim.

    Validate the old block and its unshared triangle indexing before making a
    copy. Never discard faces just because they fall inside an approximate box.
    """
    match = _legacy_vertices()
    if data.count(match) != 1:
        raise ValueError("Expected one R07 Rongjing median in the original roads OBJ")
    first = data.count("\nv ", 0, data.index(match))
    stop = first + match.count("\n")
    lines = data.splitlines(keepends=True)
    sizes = {key: data.count("\n"+key) for key in ("v ", "vt ", "vn ", "f ")}
    n = sizes["f "]
    if sizes["vn "] != n or sizes["v "] != 3*n or sizes["vt "] != 3*n or first % 3:
        raise ValueError("Unexpected shared road vertices")
    start = next(i for i, line in enumerate(lines) if line.startswith("v "))
    out = lines[:start]
    for stride in (3, 3, 1):
        out.extend(lines[start:start+first//3*stride])
        out.extend(lines[start+stop//3*stride:start+n*stride])
        start += n*stride
    slots, mat = [], None
    def indexed_face(index):
        return "f "+" ".join(f"{v}/{v}/{index}" for v in range(3*index-2, 3*index+1))+"\n"

    for line in lines[start:]:
        if line.startswith("usemtl "):
            mat = line.split()[1]
            continue
        if not line.startswith("f ") or mat is None:
            raise ValueError("R13 requires the MeshBuilder OBJ format")
        face = int(line.rsplit("/", 1)[1])
        if line != indexed_face(face):
            raise ValueError("Unexpected road face order")
        if first < 3*face <= stop:
            continue
        if not slots or mat != slots[-1]:
            slots.append(mat)
            out.append(f"usemtl {mat}\n")
        if 3*face > stop:
            line = indexed_face(face-(stop-first)//3)
        out.append(line)
    return "".join(out), slots


def _details(mb):
    def box(s, r, z, l, w, h, mat, bottom=False):
        mb.add_box(*_xy(s, r), z, l, w, h, mat, bearing_deg=RJ_BRG, bottom=bottom)

    def cyl(s, r, z, a, b, h, mat, n=12):
        mb.add_cylinder(*_xy(s, r), z, a, b, h, mat, segments=n)

    def tube(s, a, z, b, t, radius, mat):
        _add_tube_3d(mb, (*_xy(s, a), z), (*_xy(s, b), t), radius, mat, sides=8)

    # Retain the distant planted section, including its gantry and lamp sockets.
    for width, low, high, top, side in (
            (3.2, .018, .20, "curb_granite", "curb_granite"),
            (2.6, .20, .26, "median_grass", "curb_granite"),
            (1.25, .26, .68, "foliage_dark", "foliage_green")):
        mb.add_ribbon_strip([_xy(_START), _xy(-26.)], width, low, high, top, side_material=side)

    # S07/08 tall central rail transitions to the lower S01 rail east of
    # the bridge. Posts sit on splayed ballast feet directly on the asphalt.
    rail = -1.04
    for sign in (-1, 1):
        for dr, width, mat in ((.234, .086, _PAINT), (.411, .103, "r11_worn_paint")):
            mb.add_ribbon_strip([_xy(-25.99, rail+sign*dr), _xy(135., rail+sign*dr)],
                                width, .018, .022, mat, uv_scale_m=4.)
    for a, b, count, h in ((-25.76, 101.76, 42, .974), (101.76, 134.84, 11, .576)):
        pitch = (b-a)/count
        for j in range(count+1):
            s = a+j*pitch
            if j or a < 0:
                rings = [[(*_xy(s+u*x, rail+v*y), z)
                          for u, v in ((-1,1), (1,1), (1,-1), (-1,-1))]
                         for z, x, y in ((.018,.161,.189),(.052,.16,.188),(.128,.083,.084))]
                mb.add_loft(rings, _STONE, cap_end=True)
                box(s, rail, .128, .149, .14, .042, _GOLD)
                box(s, rail, .17, .114, .107, h-.08, _GOLD)
                box(s, rail, h+.09, .139, .132, .042, _GOLD)
                box(s, rail, h+.132, .116, .108, .028, _GOLD)
                for side in (-1, 1):
                    box(s+side*.059, rail, h-.308, .006, .038, .212, "road_marking_yellow")
            if j < count:
                for z in (.181, h):
                    box(s+pitch/2, rail, z, pitch-.114, .048, .042, _GOLD, True)
                for k in range(1, 18):
                    box(s+pitch*k/18, rail, .223, .024, .026, h-.223, _GOLD)

    # Rounded paved refuges, independent of the gold panels. The east one
    # meets the R10 refuge at s=144.8 without covering its keep-right sign.
    for a, b, r, half, square in ((53., 102.8, .45, .97, False),
                                  (135.15, _END, 0., 1.56, True)):
        for inset, lower, top, mat in ((0., .018, .163, "stone_paving_flagstone"),
                                      (.117, .163, .181, _STONE)):
            arc = [pi*j/14 for j in range(15)]
            pts = [_xy(a+half-(half-inset)*sin(t), r+(half-inset)*cos(t)) for t in arc]
            if square:
                pts.extend((_xy(b, r-half+inset), _xy(b, r+half-inset)))
            else:
                pts.extend(_xy(b-half+(half-inset)*sin(t), r-(half-inset)*cos(t)) for t in arc)
            mb.add_extruded_polygon(pts, lower, top, mat, uv_scale_m=2.6)
        for j in range(int((b-a-2*half)/1.2)):
            s = a+half+.45+j*1.2
            if min(abs(s-p) for p in (60., 86., 92., 139.6)) > .38:
                box(s, r, .181, .013, 2*half-.25, .002, "concrete_dark")
    for s in (56.4, 78.2, 96.2, 139.6):
        for z, rad, mat in ((.181,.203,_DARK),(.187,.181,"concrete_dark")):
            cyl(s, .50, z, rad, rad, .006, mat, 20)
    for s, r in ((52.48,.075), (52.48,.829), (51.81,.452)):
        for z, rad, h, mat in ((.018,.353,.086,"cycle_amber"),(.104,.341,.44,"bike_yellow"),
                               (.544,.342,.153,_WHITE),(.697,.341,.086,"bike_yellow"),
                               (.783,.354,.047,"cycle_amber"),(.83,.301,.025,"bike_yellow")):
            cyl(s, r, z, rad, rad, h, mat, 20)
        cyl(s, r, .855, .076, .067, .024, "concrete_dark")

    # R07 lamps start at z=.16. Support their existing collars and add
    # anchor nuts, service hatches and small reflectors without new shafts.
    for s in (-4., 28., 60., 92., 124.):
        if s not in (60., 92.):
            cyl(s, 0., .018, .415, .351, .163, _STONE, 8)
        cyl(s, 0., .181, .295, .287, .052, _SILVER, 12)
        for j in range(8):
            cyl(s+.244*cos(j*pi/4), .244*sin(j*pi/4), .233, .023, .022, .042, _DARK, 6)
        cyl(s, 0., .578, .183, .158, .073, _SILVER)
        box(s, .13, .811, .117, .032, .305, _DARK)
        box(s, .149, .824, .098, .009, .275, _SILVER)
        for z in (1.244, 1.369):
            cyl(s, 0., z, .141, .141, .047, _GOLD)

    # S08 shows the ribbed reverse of the westbound F board. Its footing
    # fits between the s=66 and s=80 tree pits, clear of the cycle track.
    s, r = 73., -14.78
    cyl(s, r, .16, .355, .287, .211, _STONE)
    cyl(s, r, .371, .249, .221, .078, _SILVER)
    cyl(s, r, .449, .171, .137, 7.025, _SILVER)
    for z in (5.963, 6.918):
        box(s, r+3.595, z, .18, 7.19, .152, _SILVER, True)
        cyl(s, r, z-.085, .197, .197, .328, _SILVER)
    mid = -10.15
    box(s+.202, mid, 5.447, .098, 4.81, 2.04, "metal_silver_clad", True)
    for j in range(8):
        box(s+.119, mid-2.31+.66*j, 5.5, .068, .055, 1.939, _SILVER)
    box(s+.266, mid, 5.482, .030, 4.735, 1.975, "sign_blue")
    for z in (5.53, 7.381):
        box(s+.289, mid, z, .017, 4.61, .032, _WHITE)
    for off in (-2.289, 2.289):
        box(s+.289, mid+off, 5.562, .017, .032, 1.819, _WHITE)
    for off in (-1.53, 0., 1.53):
        y = mid+off
        box(s+.289, y, 5.871, .017, .123, 1.122, _WHITE)
        for side in (-1, 1):
            tube(s+.299, y, 7.018, y+side*.231, 6.709, .067, _WHITE)
    for off in (-.765, .765):
        for i in range(5):
            box(s+.289, mid+off, 5.699+.337*i, .017, .049, .164, _WHITE)

    # S03 ribbed pier wraps, rounded end reflectors and lane separator
    # delineators. Keep everything inside the R07 islands / divider feet.
    for side in (-1, 1):
        r = side*10.92
        for z in (.733, 4.695):
            cyl(99., r, z, .486, .486, .061, _DARK, 28)
        def p(j, i, offset):
            theta = tau*(j/19+i/42)+offset
            return (*_xy(99.+.476*cos(theta), r+.476*sin(theta)), .775+.172*i)
        for j in range(19):
            for k in range(23):
                mb.add_quad(p(j, k, 0.), p(j, k, .039), p(j, k+1, .039), p(j, k+1, 0.),
                            _DARK, flip=True)
        for end in (-1, 1):
            for i in range(3):
                t = (i-1)*.367
                mb.add_box(*_xy(99.+end*(3.05+.646*cos(t)), r+.646*sin(t)), .475,
                           .017, .185, .155, _PAINT if i != 1 else _WHITE,
                           bearing_deg=RJ_BRG+end*t*180/pi)
        for s in (94.98, 103.02):
            for end in (-1, 1):
                box(s+end*.058, side*10.42, .254, .011, .077, .207, "road_marking_yellow")

    # Small S04 blue reflector on the existing bike-divider post at
    # the west end of the stair planter. Keep it within the ballast width.
    s, r = 16.1+(94.98-16.1)*22/26, 10.42
    box(s, r, .678, .061, .078, .072, _SILVER)
    box(s, r, .75, .049, .242, .326, _WHITE, True)
    box(s-.028, r, .796, .007, .213, .23, "sign_blue")
    for j in range(3):
        box(s-.034, r, .818+.049*j, .006, .171, .019, _WHITE)


def upgrade_median(scene, folder):
    """Call after R11 pavement generation. Keep the source OBJ for comparison."""
    folder = Path(folder)
    road = next(m for m in scene["custom_meshes"] if m["id"] == "beijing_roads")
    if any(m["id"] == "R13_Median" for m in scene["custom_meshes"]):
        return
    data, slots = _strip_legacy((folder/road["obj_path"]).read_text(encoding="utf8"))
    mb = MeshBuilder("R13_Median")
    _details(mb)
    mats = scene["materials"]
    mats[_GOLD] = dict(mats["r05_road_fence"], base_color=[.65,.54,.32], roughness=.39, metallic=.36)
    mats[_STONE] = dict(mats["concrete_medium"], texture_tint_linear=[.61,.551,.486])
    mats[_PAINT] = dict(mats["road_marking_yellow"], base_color=[.65,.497,.311], roughness=.72)
    missing = set(mb.materials_used+slots)-mats.keys()
    if missing:
        raise ValueError(f"R13 median missing materials {missing}")
    out = "meshes/R13_Roads.obj"
    (folder/out).write_text(data, encoding="utf8", newline="\n")
    mb.export_obj(folder/"meshes/R13_Median.obj")
    road.update(obj_path=out, materials=slots)
    scene["custom_meshes"].append(dict(id=mb.name, obj_path="meshes/R13_Median.obj",
                                       category="prop", source="generated", materials=mb.materials_used))
    actor = next(p for p in scene["roads"] if p["mesh_id"] == road["id"])
    scene["props"].append(dict(actor, id=mb.name, mesh_id=mb.name, category="props",
                               tags=["median", "rongjing_east_st"], source="generated"))
    for key in ("nanite_meshes", "r13_meshes"):
        index = scene.setdefault(key, [])
        for name in (road["id"], mb.name):
            if name not in index:
                index.append(name)
