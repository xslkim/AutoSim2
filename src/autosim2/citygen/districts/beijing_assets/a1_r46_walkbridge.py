"""R46. Separate Rongjing footbridge, folded fascia and stainless guard.

The dimensions and coatings are visual estimates. The original deck surface,
shaft openings, inclined flights, R36 bearings and vehicle clearance stay put.
Only the straight deck assembly is used as a face selector.
"""
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

from ...mesh_builder import MeshBuilder
from ...ue_scripts.a1_r36_curve import PIER
from . import a1_r23_overpass as bridge
from .a1_r13_mall import _retain
from .a1_r15_station import _texture
from .a1_r23_overpass import _box, _p

_WEB = "r46_bridge_skin"
_FOLD = "r46_bridge_fold"
_EDGE = "r46_bridge_hem"
_GUARD = "r46_bridge_guard"
_HALF = 1.685
_BASE = 5.39
_DEPTH = .083  # underside at 5.307, as before
_TOP = 6.054
_START, _END = -22.3, 20.3
_PITCH = .15


def _metal(scene, root):
    """One sheet of rain-washed paint. The U coordinate follows chainage."""
    rng = np.random.default_rng(46073)
    h, w = 512, 2048
    y = (np.arange(h, dtype=np.float32)[:, None]+.5)/h

    def field(rows, cols):
        grey = Image.fromarray(rng.standard_normal((rows, cols)).astype(np.float32))
        return np.asarray(grey.resize((w, h), Image.Resampling.BICUBIC))

    grain = field(h, w)
    wear = field(7, 275)
    dust = np.maximum(field(4, 106)-.85, 0.)*np.exp(-3.2*y)
    bleed = np.maximum(wear-.7, 0.)*(.65+dust)
    foot = np.exp(-32.*(1.-y))
    head = np.exp(-17.*y)
    shade = (4.2*field(3, 19)+1.85*wear+1.17*grain-12.*dust-4.*bleed
             -15.*head-(6.+3.*wear)*foot)
    color = [79., 91., 113.]+shade[..., None]+dust[..., None]*[7., 1., -5.]
    rough = np.clip(.475+.032*grain+.077*dust+.059*head+.071*foot, .31, .83)
    dy, dx = np.gradient(.64*grain+2.*wear-2.5*bleed)
    normal = np.stack([127.5-dx, 127.5+dy, 255.-.009*(dx*dx+dy*dy)], axis=2)
    m = scene["materials"]
    m[_WEB] = dict(m[bridge._ALLOY], metallic=.245, roughness=.475,
                   texture_tint_linear=[1., 1., 1.],
                   texture_id=_texture(scene, root, _WEB+"_rgb", color, True),
                   roughness_texture_id=_texture(scene, root, _WEB+"_rough",
                                                 np.repeat(rough[..., None]*255., 3, 2)),
                   normal_texture_id=_texture(scene, root, _WEB+"_nrm", normal))
    # Exposed returns catch sky reflections. Thin edges are cleaner than the web.
    m[_FOLD] = dict(m[_WEB], metallic=.35, texture_tint_linear=[1.4, 1.35, 1.28])
    m[_EDGE] = dict(m[bridge._ALLOY], metallic=.57, texture_tint_linear=[.53, .62, .77])
    m[_GUARD] = dict(m[bridge._ALLOY], metallic=.49, texture_tint_linear=[.8, .88, 1.03])


def _former_skin():
    """Match exact old triangles. Do not regenerate shifted piers or the stairs."""
    ref = MeshBuilder()
    bridge._deck(ref)
    lines = [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in ref._verts]
    remove = Counter()
    for key, tris in ref._faces_by_mat.items():
        if key == bridge._STONE:
            continue
        for tri in tris:
            heights = {round(ref._verts[i-1][2], 4) for i, _, _ in tri}
            picket = key == bridge._LIGHT and heights <= {6.343, 7.253, 7.404}
            if max(heights) < 6.19 or picket:
                remove[(key, *(lines[i-1] for i, _, _ in tri))] += 1
    return remove


def _skin(mb):
    """Continuous recessed sheet, with the rolled cap interrupted at landings."""
    x0, x1 = 99.-_HALF, 99.+_HALF
    # The walking slab closes the upper surface.
    for side in (-1, 1):
        x = 99.+side*_HALF
        for start in range(0, 284, 16):
            lo = _START+start*_PITCH
            hi = min(_END, lo+16*_PITCH)
            u = ((start//16) % 2)*.5
            v = u+(hi-lo)/4.8
            mb.add_quad(_p(x, lo, _BASE), _p(x, hi, _BASE),
                        _p(x, hi, 6.063), _p(x, lo, 6.063), _WEB,
                        uvs=((u, .998), (v, .998), (v, .002), (u, .002)), flip=side > 0)
        r = _END if side > 0 else _START
        mb.add_quad(_p(x0, r, _BASE), _p(x1, r, _BASE),
                    _p(x1, r, 6.063), _p(x0, r, 6.063), _FOLD, flip=side < 0)
        _box(mb, x+.036*side, -1., 6.048, .125, 37.5, .081, _EDGE, True)
        _box(mb, x+.04*side, -1., 6.129, .143, 37.5, .036, _GUARD, True)
    mb.add_quad(_p(x0, _START, _BASE), _p(x1, _START, _BASE),
                _p(x1, _END, _BASE), _p(x0, _END, _BASE), _FOLD, uv_scale_m=3.4)


def _rib(mb, i):
    """One bent channel. All three runs share their mitres and the same pitch."""
    r = _START+(i+.5)*_PITCH
    across = 17 <= i < 267
    seat = min(abs(r-PIER), abs(r+10.92)) < .49
    # The ribs terminate against the two actual bearing pads at each pier.
    end = _HALF if across else _HALF-.006
    spans = [(-end, end)]
    if seat:
        spans = [(-end, -1.415), (-.65, .65), (1.415, end)]

    # Exposed 16 mm hem with a deeper return. The outer bend reaches the
    # same minimum soffit height as the retired independent horizontal strips.
    profile = ((-.017, 0.), (-.008, _DEPTH), (.008, _DEPTH), (.017, 0.))
    if not across:
        # The stair and lift aprons have open thresholds; close the shorter
        # channel ends here instead of extending them through the approach.
        for side in (-1, 1):
            x = 99.+side*end
            cap = [_p(x, r+y, _BASE-d) for y, d in profile]
            mb.add_quad(*cap, _EDGE, flip=side > 0)
    for j, ((a, da), (b, db)) in enumerate(zip(profile, profile[1:])):
        mat = _EDGE if j == 1 else _FOLD
        za, zb = _BASE-da, _BASE-db
        if across:
            for side in (-1, 1):
                xa = 99.+side*(_HALF+da)
                xb = 99.+side*(_HALF+db)
                # Use effective distance along the two fold flanks for U.
                u = (i % 32)/32.+.005
                v = u+(.004 if j == 1 else .017)
                mb.add_quad(_p(xa, r+a, za), _p(xb, r+b, zb),
                            _p(xb, r+b, _TOP), _p(xa, r+a, _TOP), mat,
                            uvs=((u, .997), (v, .997), (v, .003), (u, .003)),
                            flip=side > 0)
        for lo, hi in spans:
            def point(s, off, depth, height):
                if across and abs(s) == end:
                    s += -depth if s < 0 else depth
                return _p(99.+s, r+off, height)
            mb.add_quad(point(lo, a, da, za), point(hi, a, da, za),
                        point(hi, b, db, zb), point(lo, b, db, zb), mat, uv_scale_m=1.78)

def _hardware(mb):
    # Narrow joint covers visible across the underside in the road approach.
    for side in (-1, 1):
        for lo, hi in ((_START, -11.42), (-10.42, PIER-.5), (PIER+.5, _END)):
            _box(mb, 99.+side*.575, (lo+hi)/2, _BASE-.081, .014, hi-lo,
                 .013, _WEB, True)
        # Each grid of five blades is supported by a clamp on the capping
        # channel. Clamps straddle a blade, not the recessed painted sheet.
        outer = 99.+side*(_HALF+_DEPTH)
        for i in range(19, 267, 5):
            r = _START+(i+.5)*_PITCH
            _box(mb, outer+.009*side, r, 5.982, .021, .047, .112, _EDGE, True)
            _box(mb, outer+.019*side, r, 6.089, .033, .071, .014, _GUARD, True)
            # Shallow exposed hex head. The base seats inside the bracket.
            centers = (outer+side*.019, outer+side*.028)
            rings = [[_p(x, r+.012*np.cos(a), 6.012+.012*np.sin(a))
                      for a in np.arange(6)*np.pi/3] for x in centers]
            for j in range(6):
                k = (j+1) % 6
                mb.add_quad(rings[0][j], rings[1][j], rings[1][k], rings[0][k],
                            _EDGE, flip=side < 0)
            for j in range(1, 5):
                mb.add_triangle(rings[1][0], rings[1][j], rings[1][j+1],
                                _GUARD, flip=side > 0)


def _guards(mb):
    """Bevel the flat bars and tubular posts. Retain all original grab rails."""
    for side in (-1, 1):
        x = 99.+side*1.609
        for i in range(261):
            r = -19.84+i*37.68/260
            post = i % 10 == 0
            # The thin bars present a narrower section toward the roadway.
            w, d, bevel = (.034, .029, .006) if post else (.016, .0095, .003)
            top = 7.393 if post else 7.254
            outline = ((w, -d+bevel), (w, d-bevel), (w-bevel, d), (-w+bevel, d),
                       (-w, d-bevel), (-w, -d+bevel), (-w+bevel, -d), (w-bevel, -d))
            for j, (a, b) in enumerate(outline):
                c, e = outline[(j+1) % len(outline)]
                mb.add_quad(_p(x+a, r+b, 6.36), _p(x+c, r+e, 6.36),
                            _p(x+c, r+e, top), _p(x+a, r+b, top), _GUARD, flip=True)
            if post:
                _box(mb, x, r, 6.376, .094, .081, .064, _EDGE, True)
                _box(mb, x, r, 7.328, .084, .072, .044, _GUARD, True)


def finish_walkbridge(scene, folder):
    """Update only the live bridge mesh and append a direct inspection camera."""
    if scene.get("r46_walkbridge"):
        return
    if any(c["id"] == "BridgeDetail" for c in scene["cameras"]):
        raise ValueError("Duplicate BridgeDetail camera")
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == bridge._BRIDGE)
    mb = MeshBuilder(spec["id"])
    for key in spec["materials"]:
        mb._faces_by_mat[key] = []
    remove = _former_skin()
    retired = sum(remove.values())
    _retain(mb, (root/spec["obj_path"]).read_text(encoding="utf8"), remove)
    if any(remove.values()):
        raise ValueError("Cannot identify the original R23 straight bridge fascia")
    before = mb.triangle_count
    _metal(scene, root)
    _skin(mb)
    for i in range(284):
        _rib(mb, i)
    _hardware(mb)
    _guards(mb)
    if len(mb.materials_used) > 60 or set(mb.materials_used)-scene["materials"].keys():
        raise ValueError("Invalid R46 bridge material slots")
    path = "meshes/R46_"+spec["id"]+".obj"
    mb.export_obj(root/path)
    spec.update(obj_path=path, materials=mb.materials_used)
    ids = scene.setdefault("r46_meshes", [])
    if spec["id"] not in ids:
        ids.append(spec["id"])
    template = next(c for c in scene["cameras"] if c["id"] == "BridgeTurn")
    scene["cameras"].append(dict(template, id="BridgeDetail",
        position_en_m=list(_p(90.95, 11.15, 0.)), height_above_surface_m=2.025,
        bearing_deg=bridge.RJ_BRG+8., pitch_deg=26., hfov_deg=67.,
        focus_id=spec["id"], description="Folded footbridge lining above the outer lane"))
    scene["r46_walkbridge"] = dict(retired=retired, added=mb.triangle_count-before,
                                   transverse_ribs=284, fascia_ribs=500, pickets=522)
