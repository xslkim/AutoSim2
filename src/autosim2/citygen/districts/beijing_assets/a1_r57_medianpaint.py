"""Paint at the foot of the Rongjing central rail and a wide S01 survey.

The original carriageway had yellow strips at both edges of a 3.2 m
planted median. That median was replaced by a narrow freestanding fence,
but its outer lines survived. S01, S06 and S08 show two close, worn
stripes on each side. Preserve the actual islands at both ends.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r06_surfaces import _field
from .a1_r13_mall import _retain, _xy
from .a1_r25_verge import _surface
from .a1_r31_rails import _AXES
from .roads_streetscape import RJ_ORIGIN

_START, _END = -25.99, 135.
_ROAD, _MEDIAN = "beijing_roads", "R13_Median"
_LINES = (("r13_ochre", "r57_buff", .234, .086), ("r11_worn_paint", "r57_rail_white", .411, .103))


def _coatings(scene, root):
    # A 13.27 m paint run. A few flaked edges expose worn asphalt, never a
    # continuous outline. The yellow has faded further than the outer white.
    w, h = 2048, 64
    v = np.abs((np.arange(h, dtype="f")[:, None]+.5)/h-.5)*2.
    for i, (_, name, _, _) in enumerate(_LINES):
        rng = np.random.default_rng(57511+i)
        def field(nx, ny):
            return _field(rng, w, h, nx, ny)
        gravel = field(1484, 21)
        stripe = field(57, 7)
        dust = field(16, 3)
        pick = field(623, 14)
        wear = .49*pick+.56*gravel+.26*stripe+.23*dust+1.28*v**6
        cut = np.clip((wear-1.607-.117*i)*1.92, 0., 1.)
        tint = np.array(([190., 148., 109.], [202., 204., 202.])[i], dtype="f")
        road = np.array([70., 75., 79.], dtype="f")
        grain = 9.02*gravel+4.53*pick+4.04*stripe+3.13*dust
        base = tint+grain[:, :, None]+(road-tint)*cut[:, :, None]
        rough = 153.+4.19*gravel+3.14*stripe+6.517*dust+32.*cut
        relief = .15*gravel-.42*cut+.038*pick
        _surface(scene, root, name, base, relief, rough, .234)
        scene["materials"][name].update(specular=.36, roughness=.607)


def _strip(mb, pts, sr):
    changed = 0
    for src, dest, offset, width in _LINES:
        keep = []
        marked = []
        for face in mb._faces_by_mat[src]:
            rows = [v-1 for v, _, _ in face]
            t, r = sr[rows].T
            if (abs(min(t)-_START) < .001 and abs(max(t)-_END) < .001
                    and np.max(abs(pts[rows, 2]-.022)) < .00001):
                sign = np.sign(r.mean()+1.04)
                across = (r+1.04-sign*offset)/width
                if not np.allclose(abs(across), .5, atol=.001):
                    raise ValueError("Unexpected central line width")
                # Wrap the long axis only. Keep a narrow filtered margin on each side.
                u = t/13.27+.057*sign
                v = .50-.91*across
                tri = []
                for (p, _, n), a, b in zip(face, u, v):
                    mb._uvs.append((float(a), float(b)))
                    tri.append((p, len(mb._uvs), n))
                marked.append(tuple(tri))
            else:
                keep.append(face)
        if len(marked) != 4:
            raise ValueError(f"Unexpected number of {src} rail faces")
        mb._faces_by_mat[src] = keep
        mb._faces_by_mat[dest] = marked
        changed += len(marked)
    return changed


def _trim(mb, pts, sr):
    # Original triangles run from one end of the old median to the other.
    # Restrict each to the two remaining sections and preserve its UV span.
    retired = 0
    for material in ("road_marking_yellow", "r25_amber"):
        keep = []
        for tri in mb._faces_by_mat[material]:
            rows = [v-1 for v, _, _ in tri]
            t, r = sr[rows].T
            if not (abs(t.min()+107.30)<.001 and abs(t.max()-144.79)<.001 and
                    np.max(abs(abs(r)-1.85))<.076 and np.max(pts[rows, 2])<.022):
                keep.append(tri)
                continue
            retired += 1
            uv = np.array([mb._uvs[i-1] for _, i, _ in tri])
            du = (uv[t.argmax()]-uv[t.argmin()])/(t.max()-t.min())
            # When both endpoints have different transverse UVs, use the
            # pair at the same lateral position and height instead.
            for i, p in enumerate(rows):
                for j, q in enumerate(rows):
                    if (t[j]>t[i]+1. and abs(r[i]-r[j])<.001
                            and abs(pts[p, 2]-pts[q, 2])<.00001):
                        du = (uv[j]-uv[i])/(t[j]-t[i])
            for end, left in ((_START, True), (_END, False)):
                part = []
                for i, corner in enumerate(tri):
                    if (t[i]<end)==left:
                        part.append(corner)
                        continue
                    ref = rows[i]
                    mb._verts.append((*_xy(end, float(r[i])), float(pts[ref, 2])))
                    mb._uvs.append(tuple(uv[i]+du*(end-t[i])))
                    part.append((len(mb._verts), len(mb._uvs), corner[2]))
                keep.append(tuple(part))
        mb._faces_by_mat[material] = keep
    if retired != 16:
        raise ValueError(f"Unexpected legacy strip geometry: {retired}")
    return retired


def finish_medianpaint(scene, folder):
    if scene.get("r57_medianpaint") or not scene.get("r56_lanekit"):
        return
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    _coatings(scene, root)
    stats = {}
    for key, fn in ((_ROAD, _trim), (_MEDIAN, _strip)):
        spec = specs[key]
        mb = MeshBuilder(key)
        _retain(mb, (root/spec["obj_path"]).read_text("utf8"), Counter())
        pts = np.asarray(mb._verts)
        sr = (pts[:, :2]-RJ_ORIGIN)@_AXES
        stats[key] = fn(mb, pts, sr)
        rel = f"meshes/R57_{key}_lines.obj"
        mb.export_obj(root/rel)
        spec.update(obj_path=rel, materials=mb.materials_used)
        scene.setdefault("r57_meshes", []).append(key)
    # The panorama does not uniquely fix the lens or the principal point.
    # Fit both piers, the corner of the station, the camera boom and lift.
    # Keep the earlier narrower shot for inspection of the white pole.
    view = next(v for v in scene["cameras"] if v["id"]=="PlazaSightline")
    for name, x, y, z, angle, pitch, hfov, note in (
        ("TwoCrossings", 116.49, -4.29, 2.74, 158.41, -6.2, 113.76,
         "S01 wide view across the median, Yizhuang viaduct, station and footbridge"),
        ("RailPaint", 42.7, -4.94, 1.76, 116.27, -13.04, 76.1,
         "Low oblique survey of the central fence shoes and painted margin outside the mall"),
    ):
        scene["cameras"].append(dict(view, id=name, position_en_m=[*_xy(x,y),0.],
                                     height_above_surface_m=z, bearing_deg=angle, pitch_deg=pitch,
                                     hfov_deg=hfov, description=note))
    scene["r57_medianpaint"] = dict(interval_m=[_START, _END], edited_faces=stats, measured=False)
