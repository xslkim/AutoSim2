"""R34. Root flares, trunk taper and limewash on the two winter avenues.

Only the lower stem and the first branch union are recut. The crown position,
ground furniture, R29 shoot anchors and R32 soil are independent constraints.
"""
from math import cos, radians, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r21_street_trees as avenue
from . import a1_r27_grove as grove
from .a1_r06_surfaces import _normal
from .a1_r09_environment import share_smooth_vertices
from .a1_r29_canopy import _collar
from .roads_streetscape import _stable_seed


_SOURCE = "R21_Avenue"
_PATH = "meshes/R34_Avenue.obj"
_BARK = "r09_bark"
_CHALK = "r21_chalk"
# R29's wraps, scars and R32's chips sit directly on these old facets.
_ANCHORED = {0, 1, 4, 6, 12, 13, 17, 18}
_FINISH = ("r34_weathered", "r34_silver", "r34_wash")


def _paint(scene, root):
    """A full circumference and 4.4 m in V. Pale chalk breaks in the cracks."""
    w, h = 512, 2048
    rng = np.random.default_rng(340091)
    u = (np.arange(w, dtype="f")+.5)[None, :]/w
    v = 1.-(np.arange(h, dtype="f")+.5)[:, None]/h

    def field(x, y):
        im = Image.fromarray(np.pad(rng.standard_normal((y, x), dtype="f"), 2, mode="wrap"))
        return np.asarray(im.resize((w, h), Image.Resampling.BICUBIC,
                                    box=(2, 2, x+2, y+2)))

    def write(key, value, colour=False):
        rel = "textures/"+key+".png"
        im = Image.fromarray(np.clip(value+.5, 0., 255.).astype("uint8"))
        im.convert("RGB").save(root/rel, compress_level=2)
        scene["textures"].append(dict(id=key, path=rel, srgb=colour, source="generated"))
        return key

    # Narrow twisting plates split into smaller scales, with a worn, lighter
    # edge. Both pigment and microrelief use the same fissure field.
    def unit(x):
        return np.clip(x, 0., 1.)

    wash = field(15, 12)
    crown = field(8, 21)
    scale = field(82, 157)
    grain = field(296, 531)
    pores = rng.standard_normal((h, w), dtype="f")
    along = .86*field(27, 16)+.27*field(31, 45)+.102*grain
    t = 32.*u+.25*along+.077*scale+.23*np.sin(tau*(5.*u+2.*v))
    depth = .75*field(39, 34)+.22*scale+.053*pores
    fissure = np.exp(-((t-np.rint(t))/.103)**2)*unit(.62+.49*depth)
    crag = unit((.29-abs(depth))*3.9)*unit(.73-.5*along)
    chip = unit(-.07+.92*fissure+.86*crag-.49*grain-.41*scale)
    split = np.maximum(fissure, .68*crag)
    relief = .91*along+.53*scale+.22*grain+.078*pores-1.24*split-.33*chip
    nr = write("r34_rind_n", _normal(relief, .433))
    rough = write("r34_rind_r", 202.+15.*split+7.*wash+10.*grain+3.*pores)
    y = 86.+11.*crown+9.*along+6.4*scale+7.2*grain+2.8*pores-39.*split
    bark = np.stack([y+6.5, y-2.+2.7*wash, y-12.+3.3*wash], axis=-1)
    mud = unit((.103-v+.006*grain+.014*wash)/.071)
    chalk = (184.+5.*crown+6.2*wash+9.*scale+7.*grain-28.*split-31.*mud)
    chalk = chalk[...,None]+np.array([2., .3, -5.3], dtype="f")
    top = .279+.0072*field(14, 1)+.0038*scale+.0021*grain
    rim = unit((top-v)*290.+.46)*unit((v-.045+.009*scale)*57.)
    mats = scene["materials"]
    for k, name in enumerate((*_FINISH, "r34_old_lime")):
        if k == 3:
            # R10 uses metre UVs, with no continuous full-height V chart.
            coverage = .77*unit(1.-1.05*chip+.175*scale+.137*wash)
            light = 1.
        else:
            loss = unit(chip*(1.46-.22*k)+.23*scale+.157*wash+.22*mud)
            coverage = rim*(.23+.31*k)*(1.-loss)
            light = .97-.17*mud
        rgb = (bark+(chalk-bark)*coverage[..., None])
        if k != 3:
            rgb *= light[...,None]
        colour = write(name+"_c", rgb, True)
        mats[name] = dict(mats[_BARK], texture_id=colour, normal_texture_id=nr,
                          roughness_texture_id=rough, texture_tint_linear=[1.]*3,
                          uv_scale=[1., 1.] if k != 3 else [1.62, .411],
                          specular=.213, roughness=.815, source="generated")
    # A subtle lift in the older branch colour keeps the first fork continuous.
    mats["r34_limb"] = dict(mats[_BARK], texture_tint_linear=[1.16, 1.37, 2.08])


def _source_rings(tri, count, xyz):
    """Decode _wood's original paired triangles in growth order."""
    pairs = tri.reshape(-1, count, 2, 3, 3)
    ia = pairs[:,:,0,0,0]
    ib = pairs[:,:,1,2,0]
    if not (np.array_equal(ia[:,0], pairs[:,-1,0,1,0]) and
            np.array_equal(ib[:-1], ia[1:])):
        # R21 uses distinct OBJ vertices either side of the paint seam.
        if (not np.array_equal(xyz[ia[:,0]], xyz[pairs[:,-1,0,1,0]]) or
                not np.array_equal(xyz[ib[:-1]], xyz[ia[1:]])):
            raise ValueError("Unexpected R21 stem topology")
    return xyz[np.vstack([ia, ib[-1:]])]


def _stitch(mb, rings, mat, u0, heights):
    """Soft radial normals with explicit shared values at the rear UV seam."""
    along = np.gradient(rings, axis=0)
    across = np.roll(rings, -1, axis=1)-np.roll(rings, 1, axis=1)
    normal = np.cross(across, along)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    n = rings.shape[1]
    prev = None
    for k, row in enumerate(rings):
        cur = [mb._add_vn(tuple(x)) for x in normal[k].tolist()]
        if prev:
            for i in range(n):
                j = (i+1) % n
                a, b = u0+i/n, u0+(i+1)/n
                lo, hi = heights[k-1], heights[k]
                mb.add_quad(tuple(rings[k-1, i]), tuple(rings[k-1, j]), tuple(row[j]), tuple(row[i]),
                            mat, uvs=((a, lo), (b, lo), (b, hi), (a, hi)))
                fs = mb._faces_by_mat[mat]
                for idx, norms in ((-2, (prev[i], prev[j], cur[j])),
                                   (-1, (prev[i], cur[j], cur[i]))):
                    fs[idx] = tuple((v, uv, nx) for (v, uv, _), nx in zip(fs[idx], norms))
        prev = cur


def _ease(v):
    x = np.clip(v, 0., 1.)
    return x*x*(3.-2.*x)


def _shape(old, pit, rng):
    """Bend the lower bole around an uneven flare, ending at the old fork."""
    # Subdivide in both directions, preserving the first fork's exact edge.
    rows = np.empty((25, 28, 3))
    rows[::2, ::2] = old
    mid = (old+np.roll(old, -1, axis=1))*.5
    rows[::2, 1::2] = mid
    rows[1::2] = .5*(rows[::2][1:]+rows[::2][:-1])
    center = rows.mean(axis=1)
    rel = rows-center[:, None]
    height = center[:, 2:3]-.16
    a = np.arange(28)*tau/28
    yaw = radians(90.-pit.bearing)+rng.uniform(-.29, .29)
    phase = rng.uniform(0., tau)
    rise = _ease(height/.75)*(1.-_ease((height-1.11)/.85))
    lean = rng.uniform(.049, .11)*rng.choice((-1., 1.))
    center[:, :2] += (lean*rise)*np.array([cos(yaw), sin(yaw)])
    center[:, :2] += .032*rise*np.sin(height*3.6+phase)*np.array([-sin(yaw), cos(yaw)])
    # Irregular fluting continues the six old roots into the sapwood.
    flare = np.zeros_like(rows[:,:,0])
    for i in range(6):
        angle = yaw+i*2.4+rng.uniform(-.27,.27)
        flare += rng.uniform(.11,.31)*np.exp((np.cos(a-angle+.48*height)-1.)*35.)
    flare *= 1.-_ease((height-.04)/rng.uniform(.42,.79))
    age = rng.uniform(-.086, .111)
    scallop = (.039*np.sin(8.*a+.58*height+phase)+.024*np.cos(5.*a-1.61*height)
               +.021*np.sin(3.*a+height*4.1+phase))
    union = .125*np.exp(-((height-2.61)/.36)**2)*(.65+.35*np.cos(3*a+phase))
    factor = 1.+(age+flare+scallop+union)*(1.-_ease((height-2.03)/.83))
    rel *= factor[...,None]
    shaped = center[:,None]+rel
    shaped[-1] = rows[-1]
    return shaped


def _union(mb, source, xyz, rng):
    """Sweep a rounded collar onto the first substantial lateral branch."""
    # 224 trunk panels, 144 buttress and 84 pruning triangles. A leader
    # has 5, 6 or 7 double spans of 11 sides before the first 8-sided fork.
    for j in (672, 716, 760):
        if source[j+14,1,0] == source[j,0,0]:
            break
    else:
        raise ValueError("Missing R21 branch base")
    old = _source_rings(source[j:j+48], 8, xyz)
    rings = np.empty((7, 8, 3))
    rings[::2] = old
    rings[1::2] = .5*(old[1:]+old[:-1])
    center = rings.mean(axis=1)
    t = np.arange(8)*tau/8.
    bulge = np.array([.04, .23, .37, .27, .107, .023, 0.])[:,None]
    # Compression wood is heaviest beneath the branch.
    skew = np.clip((center[:,None,2]-rings[:,:,2])*6., -.4, .4)
    rings += (rings-center[:,None])*(bulge*(1.+skew+.11*np.sin(t*3.)))[...,None]
    _stitch(mb, rings, "r34_limb", rng.random(), np.linspace(0., .41, 7))
    return j


def _graft(rings, source, xyz):
    """Bridge the old open butt joint to the first 11-sided leader.

    Both old end rings lay on the same centre, but had different inclinations.
    Preserve each of the 11 upper corners. Sample the straight edges between
    them to receive the 28 vertices of the lower bole without changing shape.
    """
    leader = _source_rings(source[452:518], 11, xyz)
    start, end = rings[-3], leader[-1]
    boundary = np.rint(np.linspace(0., 28., 12))
    pieces = np.vstack([end, end[0]])
    target = np.stack([np.interp(np.arange(28), boundary, a) for a in pieces.T], 1)
    target = min((np.roll(target, i, axis=0) for i in range(28)),
                 key=lambda r: np.sum((r-start)**2))
    a, b, knot = start.mean(0), end.mean(0), leader[0].mean(0)
    t = np.linspace(0., 1., 9)[1:,None,None]
    centre = (1.-t)**2*a+2.*(1.-t)*t*knot+t*t*b
    radial = (1.-t)*(start-a)+t*(target-b)
    throat = centre+radial*(1.+.19*np.sin(t*np.pi)**2)
    return np.concatenate((rings[:-2], throat))


def _buttresses(mb, pit, rng):
    """Taper into the soil before the kerb instead of ending in sharp spikes."""
    for i in range(rng.randint(4, 7)):
        a = i*2.39996+rng.uniform(-.19, .21)
        turn = rng.uniform(-.47, .47)
        span = rng.uniform(.411, .535)
        width = rng.uniform(.047, .075)
        nodes = []
        for radius, height, s in ((.07, .415, 0.), (.164, .257, .11),
                                  (.237, .192, .24), (span*.81, .163, .68),
                                  (span, .146, 1.)):
            nodes.append(avenue._shift((*pit.xy,0.), a+s*turn, radius, height))
        avenue._wood(mb, nodes, [width*f for f in (.88, 1.13, .83, .36, .056)],
                     7, rng.random())


def _stems(mb, points, groups):
    pits = list(avenue._pits())
    chalk, bark = groups[_CHALK], groups[_BARK]
    if len(chalk) != 112*len(pits) or len(pits) != 27:
        raise ValueError("Unknown R21 avenue layout")
    # The R22 OBJ retains R21's vt order, including the run assigned to lime.
    starts = np.searchsorted(bark[:,0,1], chalk[::112,0,1]-168)
    if not np.array_equal(bark[starts,0,1], chalk[::112,0,1]-168):
        raise ValueError("Unrecognized R21 texture seams")
    use = np.ones(len(bark), dtype=bool)
    white = np.ones(len(chalk), dtype=bool)
    xyz = np.empty((len(points),3))
    for index, (start, pit) in enumerate(zip(starts, pits)):
        if 8 <= index < 12:  # remote eastern blocks
            continue
        rng = Random(_stable_seed(f"r34:{pit.xy}"))
        source = bark[start:start+820]
        coat = chalk[index*112:(index+1)*112]
        faces = np.concatenate((source[:56], coat, source[56:224]))
        ids = np.unique(np.concatenate((source, coat))[:,:,0])
        xyz[ids] = np.array([list(map(float,points[i][2:].split())) for i in ids])*.01
        original = _source_rings(faces, 14, xyz)
        if np.linalg.norm(original[0,:,:2].mean(axis=0)-pit.xy) > .015:
            raise ValueError("Unexpected tree centre")
        use[start:start+224] = False
        white[index*112:(index+1)*112] = False
        anchored = index in _ANCHORED
        rings = original if anchored else _graft(_shape(original, pit, rng), source, xyz)
        level = rings.mean(axis=1)[:,2]-.16
        wash = rng.uniform(.79, 1.145) if not anchored else level[6]
        v = np.interp(level, [-.08, .07, wash, max(3.82,level[-1])], [.015, .061, .279, .961])
        style = 0 if index in (21, 22) else rng.choice((0, 1, 1, 2, 2))
        _stitch(mb, rings, _FINISH[style], rng.random(), v)
        if not anchored:
            first = _union(mb, source, xyz, rng)
            use[start+452:start+518] = False
            use[start+first:start+first+48] = False
            use[start+224:start+368] = False
            _buttresses(mb, pit, rng)
            if index in (2, 5, 14, 16, 19, 21, 24, 26):
                lo = rings[:-1]
                hi = rings[1:]
                # Reuse R29's end grain, inset on the actual deformed surface.
                tri = np.stack([lo, np.roll(lo,-1,axis=1), np.roll(hi,-1,axis=1), hi], axis=2)
                tri = tri.reshape(-1,4,3)[:,(0,1,2,0,2,3)].reshape(-1,3,3)
                _collar(mb, tri, radians(90.-pit.bearing)+rng.choice((1.,-1.))*2.26, False, rng)
    groups[_BARK] = bark[use]
    groups[_CHALK] = chalk[white]
    return int((~use).sum()+(~white).sum())


def _combine(mb, fields, groups):
    share_smooth_vertices(mb)
    offsets = np.array([len(field)-1 for field in fields])
    points, uv, normals = fields
    points.extend(f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x,y,z in mb._verts)
    uv.extend(f"vt {u:.5f} {v:.5f}" for u,v in mb._uvs)
    normals.extend(f"vn {x:.5f} {y:.5f} {z:.5f}" for x,y,z in mb._normals)
    for mat, faces in mb._faces_by_mat.items():
        tri = np.asarray(faces)+offsets
        groups[mat] = np.concatenate((groups[mat],tri)) if mat in groups else tri


def finish_bark(scene, folder):
    """R34 only. Keep the R22 index and all original foliage materials."""
    specs = {s["id"]:s for s in scene["custom_meshes"]}
    if _SOURCE not in specs or specs[_SOURCE]["obj_path"] == _PATH:
        return
    root = Path(folder)
    spec = specs[_SOURCE]
    fields, _, groups = grove._read(root/spec["obj_path"])
    before = sum(map(len, groups.values()))
    mb = MeshBuilder("R34_Rind")
    removed = _stems(mb, fields[0], groups)
    _combine(mb, fields, groups)
    _paint(scene, root)
    if not set(groups) <= scene["materials"].keys():
        raise ValueError("R34 needs R29 pruning materials")
    count = grove._write(root/_PATH, _SOURCE, fields, groups)
    if count != before+mb.triangle_count-removed:
        raise ValueError("Avenue triangle count changed unexpectedly")
    spec.update(obj_path=_PATH, materials=list(groups))
    for a in scene["vegetation"]:
        if a.get("mesh_id") == _SOURCE:
            a["material_overrides"] = dict(a.get("material_overrides") or {}, r09_bark="r34_limb")
        elif a.get("mesh_id") == "beijing_trees":
            a["material_overrides"] = dict(a.get("material_overrides") or {}, r10_lime="r34_old_lime")
    ids = scene.setdefault("r34_meshes", [])
    if _SOURCE not in ids:
        ids.append(_SOURCE)
    scene["r34_bark"] = dict(stems=23, reshaped=15, original_surfaces=len(_ANCHORED),
                             triangle_delta=count-before)
