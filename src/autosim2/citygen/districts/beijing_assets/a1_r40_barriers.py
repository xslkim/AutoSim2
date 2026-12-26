"""Rongjing champagne barriers. Remap the original castings in place.

The pickets, feet and handrails share a set of procedural finish maps.
Only the clamps and fasteners are added geometry. The street alignment,
low bridge bypass, road paint, reflectors and parking hoops stay in place.
"""
from math import cos, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image

from ...mesh_builder import MeshBuilder
from . import a1_r31_rails as rail
from .a1_r36_divider import _fence
from .roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point


_CLIPS = "R40_RailClamps"
_METAL = "r40_zinc"
_RIM = "r40_rolled_lip"
_JOINT = "r40_cast_sleeve"
_SEAT = "r40_joint_shadow"
_MAPS = {"r31_ochre", "r31_straw", "r31_patina", "r31_ballast", "r31_moulding"}
_KNOTS = np.r_[np.linspace(16.1, 94.98, 27), np.linspace(103.02, 150.1, 16)]
_SHIFT = np.asarray([_fence(t) for t in _KNOTS])


def _finish(scene, folder):
    # Atlas from the bottom up: 64 narrow pickets, 16 fluted post faces,
    # tie rail, exposed horizontal surfaces and the pressed shoe. The OBJ
    # importer flips V. Leave gutters between bands for filtered mips.
    rng = np.random.default_rng(40439)
    w, h = 2048, 1024
    x = (np.arange(w, dtype=np.float32)[None, :] + .5) / w
    y = 1. - (np.arange(h, dtype=np.float32)[:, None] + .5) / h

    def noise(nx, ny):
        grid = rng.standard_normal((ny, nx), dtype=np.float32)
        return np.asarray(Image.fromarray(grid).resize((w, h), Image.Resampling.BICUBIC))

    def band(a, b):
        return np.clip((y-a) / (b-a), 0., 1.)

    grain, haze = noise(w, h), noise(17, 24)
    stipple, trails = noise(837, 362), noise(359, 15)
    pits = np.clip((stipple + .53*grain + .34*trails - 2.46)*1.26, 0., 1.)
    # Continuous grime starts at the weld line and fades upwards.
    dirt = np.clip(.85 + .25*haze + .27*trails, .18, 1.44)
    picket = y < .442
    shaft = (y >= .442) & (y < .666)
    tie = (y >= .666) & (y < .762)
    top = (y >= .762) & (y < .862)
    base = y >= .862
    metal_height = np.where(picket, band(.017, .427), np.where(shaft, band(.455, .651),
                            np.where(tie, band(.679, .748), band(.876, .985))))
    across = np.where(picket, (64*x) % 1., (16*x) % 1.)
    edge = np.where(picket | shaft, np.minimum(across, 1.-across),
                    np.minimum(metal_height, 1.-metal_height))
    catch = np.clip((.113-edge)*14., 0., 1.) * (~top)
    pressing = shaft * np.exp(-((np.abs(across-.5)-.234)/.019)**2)
    brushed = .57 * grain + .43 * noise(69, h)
    grime = dirt * np.where(base, .52 + .52*np.exp(-metal_height*3.),
                    np.where(top, .16, np.where(tie, .14 + .13*(1.-metal_height),
                             .04 + .71*np.exp(-metal_height*8.))))
    runoff = np.clip(trails - .43, 0., 2.) * (shaft | picket) * np.exp(-metal_height*3.4)
    welding = (picket | shaft) * np.exp(-metal_height*38.)
    abuse = pits * np.clip(.25 + .51*grime + .53*welding + .37*catch, 0., 1.)
    value = (232. + 5.6*haze + 2.6*brushed + 1.6*trails - 45.*grime
             - 12.*runoff - 22.*pressing - 17.*welding + 15.*catch)
    rgb = np.stack([value - 39.*abuse, value - 91.*abuse + 3.*grime,
                    value - 119.*abuse + 12.*grime], axis=2)
    rough = np.clip(.354 + .043*haze + .033*stipple + .02*brushed + .31*grime
                    + .17*abuse + .12*pressing - .105*catch, .225, .85)
    relief = -.55*catch - .49*pressing - .43*abuse + .014*grain + .016*trails
    dy, dx = np.gradient(relief)
    normal = np.stack((-dx, dy, np.ones_like(dx)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)

    def save(suffix, arr, color=False):
        tid = "r40_rail_" + suffix
        rel = "textures/" + tid + ".png"
        image = np.clip(np.rint(arr), 0., 255.).astype(np.uint8)
        if image.ndim == 2:
            image = np.repeat(image[..., None], 3, axis=2)
        (folder / rel).parent.mkdir(exist_ok=True, parents=True)
        Image.fromarray(image).save(folder / rel, compress_level=1)
        scene["textures"].append(dict(id=tid, path=rel, srgb=color, source="generated"))
        return tid

    rgb = save("coat", rgb, True)
    rgh = save("roughness", 255.*rough)
    nrm = save("relief", 127.5*(normal + 1.))
    materials = scene["materials"]
    # Slightly warm powder coat. Road dust desaturates the foot castings.
    for key, srgb, metal in (
        ("r31_ochre", (207, 186, 144), .395),
        ("r31_straw", (216, 200, 166), .34),
        ("r31_patina", (188, 166, 128), .342),
        ("r31_ballast", (184, 171, 147), .219),
        ("r31_moulding", (224, 208, 169), .464),
    ):
        tint = [((v/255. + .055)/1.055)**2.4 for v in srgb]
        materials[key].update(texture_id=rgb, normal_texture_id=nrm,
                              roughness_texture_id=rgh, base_color=[1., 1., 1.],
                              texture_tint_linear=tint, metallic=metal, uv_scale=[1., 1.])
    for name, color, metal, roughness in (
        (_METAL, [.615, .61, .573], .766, .291),
        (_JOINT, [.548, .47, .336], .389, .437),
        (_RIM, [.738, .669, .523], .505, .303),
        (_SEAT, [.189, .161, .138], .36, .622),
    ):
        materials[name] = dict(materials["r13_champagne"], base_color=color,
                               metallic=metal, roughness=roughness)


def _update_uv(scene, folder, spec, posts):
    # R31 and the bridge closure use one UV per corner. Touch only those
    # vt records: the R36 lane markings still need their original charts.
    text = (folder / spec["obj_path"]).read_text("utf8")
    header, normal_faces = text.split("\nvn ", 1)
    geometry, uv = header.split("\nvt ", 1)
    lines = ("vt " + uv).splitlines()
    xyz = np.fromstring(geometry.split("\nv ", 1)[1].replace("\nv ", " "), sep=" ").reshape(-1, 3)*.01
    xyz[:, :2] = (xyz[:, :2] - RJ_ORIGIN) @ rail._AXES
    n = 0
    for block in normal_faces.split("\nusemtl ")[1:]:
        key, raw = block.split("\nf ", 1)
        if key not in _MAPS:
            continue
        faces = np.fromstring(raw.replace("\nf ", " ").replace("/", " "), sep=" ",
                              dtype=np.int32).reshape(-1, 3, 3) - 1
        if not np.array_equal(faces[:, :, 0], faces[:, :, 1]):
            raise ValueError("Expected R31 independent UV corners")
        s, r, z = xyz[faces[:, :, 0]].transpose(2, 0, 1)
        ds, dr, dz = (np.ptp(q, axis=1, keepdims=True) for q in (s, r, z))
        mid = .5*(s.min(1, keepdims=True)+s.max(1, keepdims=True))
        side = np.sign(r.mean(1, keepdims=True))
        if key == "r31_moulding":
            high = (abs(z[:, 0] - (rail._HIGH + .114)) < 1.e-5)
            low = (abs(z[:, 0] - (rail._LOW + .114)) < 1.e-5)
            # Both top triangles share the same s bounds, even on the curve.
            for i in np.flatnonzero((dz[:, 0] < .00001) & (high | low)):
                nominal = -1.04 if high[i] else 10.42 * side[i, 0]
                if -15. < mid[i, 0] < 151.:
                    posts.add((round(float(mid[i, 0]), 4), float(nominal)))
        upright = (dz > .30) & (np.maximum(ds, dr) < .157)
        picket = upright & (np.maximum(ds, dr) < .037)
        columns = np.where(picket, 64., 16.)
        axis = np.where(ds >= dr, s, r)
        ratio = (axis - axis.min(1, keepdims=True)) / np.maximum(1.e-6, np.maximum(ds, dr))
        vert = (z-z.min(1, keepdims=True)) / np.maximum(dz, 1.e-6)
        phase = (mid*5.73 + 17.9*side) % 1.
        u0 = (np.floor(columns*phase) + .049 + .902*ratio)/columns
        v0 = np.where(picket, .017+.410*vert, .455+.196*vert)
        # Longitudinal chart for rail sides. The dust, pitting and glints
        # continue across adjacent triangles and stay distinct on each run.
        u1 = np.where(ds >= dr, s, r + mid)/4.163 + side*.317
        v1 = .679 + .069*vert
        if key == "r31_ballast":
            v1 = .876 + .109*np.clip((z-.018)/.102, 0., 1.)
        u = np.where(upright, u0, u1)
        v = np.where(upright, v0, v1)
        # Flat surfaces must be parameterized in their original road plane.
        top = dz < .00001
        u = np.where(top, s/3.87 + .12*side, u)
        centre = np.where(r > 8., 10.42 + np.interp(s, _KNOTS, _SHIFT),
                          np.where(r < -8., -10.42, np.where(r < -.5, -1.04, 0.)))
        v = np.where(top, .812 + .204*(r-centre), v)
        # Subtract an integer per triangle, preserving wrapped interpolation.
        # Raw station/texture length reaches 67 repeats and would quantize
        # away chip and sleeve detail in half-precision static mesh storage.
        u -= np.floor(u.mean(axis=1, keepdims=True))
        for idx, a, b in zip(faces[:, :, 1].ravel(), u.ravel(), v.ravel()):
            lines[idx] = f"vt {a:.6f} {b:.6f}"
        n += len(faces)
    rel = f"meshes/{spec['id']}_r40.obj"
    (folder / rel).write_text(geometry + "\n" + "\n".join(lines) + "\nvn " + normal_faces,
                              encoding="utf8", newline="\n")
    spec["obj_path"] = rel
    rail._register(scene, "r40_meshes", spec["id"])
    return n


def _clamps(mesh, posts):
    """Recessed clips on the inner and outer faces of the rail sockets.

    Each point follows the same piecewise-linear R36 displacement as its
    original support. Even a foot on a change of slope is still seated.
    """
    groups = {}
    for s, nominal in sorted(posts):
        groups.setdefault(nominal, []).append(s)
    rng = np.random.default_rng(40943)
    for nominal, run in groups.items():
        h = rail._HIGH if abs(nominal) < 5. else rail._LOW
        for i, station in enumerate(run):
            def at(x, y, z):
                s = station + x
                shift = float(np.interp(s, _KNOTS, _SHIFT)) if nominal > 0. else 0.
                return (*_line_point(RJ_ORIGIN, RJ_BRG, s, nominal + shift - y), z)

            def strip(x1, x2, half_width, z0, z1, material):
                rings = [[at(x, y, z) for x, y in ((x2, -half_width), (x2, half_width),
                          (x1, half_width), (x1, -half_width))] for z in (z0, z1)]
                mesh.add_loft(rings, material, cap_start=True, cap_end=True)

            def stud(anchor, side, z, face, radius, material):
                # Captive zinc hex head. Its rear is buried in the sleeve.
                phi = rng.uniform(0., tau/6)
                rim = [(radius*cos(phi+j*tau/6), radius*sin(phi+j*tau/6)) for j in range(6)]
                rings = [[at(anchor+x, side*depth, z-side*y) for x, y in rim]
                         for depth in (face-.001, face+.005)]
                mesh.add_loft(rings, material, cap_end=True)

            for side in (-1, 1):
                # A shallow pressed crown, with highlights from its ridges.
                edge = [at(x, side*.0762, h+.054+z) for x, z in
                        ((-.046, 0.), (0., -.026), (.046, 0.), (0., .026))]
                peak = at(0., side*.08, h+.054)
                for k in range(4):
                    mesh.add_triangle(edge[k-1], edge[k], peak,
                                      _RIM if k in (0, 3) else _JOINT, flip=side > 0)
                # The retaining pin belongs to the post collar, above the
                # flared casting and inside the existing rubber footprint.
                stud(.0, side, .1235, .0845, .0105, _METAL if rng.random() > .18 else _SEAT)
                # A small recessed slot on the underside of the weighted foot.
                face = .161 if abs(nominal) > 5. else .18
                x = .026 + .002*rng.random()
                mesh.add_quad(at(-x, side*(face+.0008), .027),
                              at(x, side*(face+.0008), .027),
                              at(x-.004, side*(face+.0008), .036),
                              at(-x+.004, side*(face+.0008), .036), _SEAT, flip=side > 0)
            for direction in (-1, 1):
                j = i + direction
                # No hardware hanging from the open terminal at the crossing
                # or into the gap at the west bridge pier.
                if j < 0 or j >= len(run) or abs(run[j]-station) > 3.4:
                    continue
                x1, x2 = sorted((direction*.074, direction*.153))
                strip(x1, x2, .029, h-.052, h+.006, _JOINT)
                x = direction*.148
                strip(x-.004, x+.004, .031, h-.053, h+.008, _RIM)
                # Low-friction joint between each leg and the cast sleeve.
                x = direction*.093
                strip(x-.003, x+.003, .032, .134, .185, _SEAT)
                for side in (-1, 1):
                    stud(.116*direction, side, h-.024, .029, .0095, _METAL)


def finish_barriers(scene, folder):
    if scene.get("r40_barriers"):
        return
    if not scene.get("r36_divider"):
        raise ValueError("Expected the R36 bridge alignment")
    folder = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    posts = set()
    charts = {key: _update_uv(scene, folder, specs[key], posts)
              for key in ("R31_Rails", "R36_Divider")}
    if len(posts) < 120 or _CLIPS in specs:
        raise ValueError("Unexpected Rongjing panel arrangement")
    _finish(scene, folder)
    mesh = MeshBuilder(_CLIPS)
    _clamps(mesh, posts)
    if len(mesh.materials_used) > 60 or set(mesh.materials_used) - scene["materials"].keys():
        raise ValueError("Incorrect R40 divider material layout")
    path = f"meshes/{_CLIPS}.obj"
    mesh.export_obj(folder / path)
    scene["custom_meshes"].append(dict(id=_CLIPS, obj_path=path, materials=mesh.materials_used,
                                       category="prop", source="generated"))
    parent = next(p for p in scene["props"] if p.get("mesh_id") == "R31_Rails")
    scene["props"].append(dict(parent, id=_CLIPS, mesh_id=_CLIPS,
                               material=_JOINT, material_overrides={}, tags=["R40", "Rongjing"]))
    for field in ("r40_meshes", "nanite_meshes", "r09_import_normals"):
        rail._register(scene, field, _CLIPS)
    scene["r40_barriers"] = dict(posts=len(posts), triangles=mesh.triangle_count,
                                 mapped_triangles=charts)
