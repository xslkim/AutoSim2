"""A1 weathered red metal screen, independent of the gallery and signage.

P02a, P03b and P04a guide the alternating broad and fine returns. Coating,
fastening pitch and colour drift are inferred. All maps are procedural.
The station's original blade sections, apertures and normals stay intact.
"""
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r10_side import _Elevation
from .a1_r15_station import (BACK, FIN, FAR, FRAME, FWD, RIGHT, SHELL,
                             ST_BRG, ST_CENTER, _texture)
from .a1_r34_side import _WALL
from .a1_r36_fins import _COAT as _PORTAL
from .a1_r41_galleria import _station_obj

_FIXINGS = "R45_ScreenCleats"
_BAKED = "r45_clay_cleat"
_ZINC = "r45_weathered_zinc"
_LANES = 16
_BOTTOM = .58
_HEIGHT = 15.58


def _coating(scene, root, folded):
    """16 unrolled blade finishes or 40 ridges on a 6.4 m distant panel."""
    rng = np.random.default_rng(45380 + int(folded))
    h, w = (1024, 1280) if folded else (2048, 1024)
    u = (np.arange(w, dtype="f")[None, :]+.5)/w
    z = _BOTTOM+_HEIGHT*(1.-(np.arange(h, dtype="f")[:, None]+.5)/h)
    n = 40 if folded else _LANES
    lane = np.floor(u*n).astype(int)
    phase = u*n-lane.astype("f")

    def field(rows, cols):
        pixels = rng.standard_normal((rows, cols), dtype="f")
        return np.asarray(Image.fromarray(pixels).resize((w, h), Image.Resampling.BICUBIC))

    grain = field(h, w)
    rain = np.maximum(0., field(13, w//3)-.81)
    film = field(5, n*3)
    wash = field(11, n*11)
    # Runoff below louvre rails, a cool splash line at boot height and
    # a slight loss of saturation at the parapet. Z remains common to the
    # end wall and side return even where the upper openings cut a blade.
    dirt = np.exp(-np.maximum(0., z-.765+.022*wash)*4.85)
    salt = np.exp(-np.square((z-.951-.031*film)/.087))
    drip = np.zeros_like(grain)
    line = np.zeros_like(z)
    for level in (4.076, 7.846, 8.8, 12.45, 15.62):
        drip += np.exp(-np.abs(z-level+.064)*8.1)*(.53+.57*rain)
        line += np.exp(-np.square((z-level)/.026))
    fade = np.clip((z-3.)/12., 0., 1.)
    drift = rng.uniform(-1., 1., n).astype("f")[lane]
    if folded:
        # Physically modelled fins handle the foreground. Keep a broad,
        # antialiased rib profile in the LOD already used on the other side.
        lip = np.clip((phase-.081)*7., 0., 1.)-np.clip((phase-.47)*5., 0., 1.)
        relief = 12.4*lip
        pigment = 25.1*lip-10.3+6.6*drift+3.9*field(4, 7)
        base, gloss = (106., 67., 58.), .466
    else:
        # UV padding protects the narrow leading edges through texture mips.
        lip = np.exp(-np.square((np.abs(phase-.5)-.398)/.038))
        bend = np.clip((.432-np.abs(phase-.5))/.067, 0., 1.)
        relief = bend*7.22
        pigment = 8.9*drift+6.33*lip+1.64*bend
        base, gloss = (125., 75., 62.), .422
    pit = np.maximum(grain-1.76, 0.)*dirt
    value = (pigment+4.76*film+1.23*grain+1.29*wash-4.38*rain+4.34*fade
             -11.2*drip-9.6*line-17.24*dirt+5.4*salt-7.8*pit)
    rgb = np.array(base, dtype="f")+value[..., None]*np.array([1., .78, .64], dtype="f")
    rgb[..., 1] += 2.53*drift+1.17*fade
    rgb[..., 2] += 2.81*fade+3.31*dirt
    dy, dx = np.gradient(relief+.24*grain+.47*wash-.27*pit-.82*line)
    normal = np.stack((-dx, dy, np.full_like(dx, 15.1 if folded else 21.7)), axis=-1)
    normal *= 127.5/np.linalg.norm(normal, axis=2, keepdims=True)
    rough = np.clip(gloss-.036*drift+.016*grain+.034*wash+.067*rain+.101*drip
                    +.125*dirt-.047*lip, .254, .841)
    key = "r45_fold" if folded else "r45_oxide"
    return dict(texture_id=_texture(scene, root, key+"_bc", rgb, True),
                normal_texture_id=_texture(scene, root, key+"_n", normal+127.5),
                roughness_texture_id=_texture(scene, root, key+"_r",
                                             np.repeat((rough*255.)[..., None], 3, axis=2)))


def _materials(scene, root):
    mats = scene["materials"]
    blade = _coating(scene, root, False)
    # The front has a shallower highlight than the Hongda return. Retain
    # R36's own specular and metallic values on the folded entrance noses.
    for key in (FIN, _PORTAL):
        mats[key] = dict(mats[key], **blade)
    mats[FAR] = dict(mats[FAR], **_coating(scene, root, True))
    mats[_BAKED] = dict(mats["portal_metal_dark"], base_color=[.338, .179, .145],
                        metallic=.322, roughness=.48, specular=.382)
    mats[_ZINC] = dict(mats["metal_silver_clad"], base_color=[.464, .469, .451],
                       metallic=.64, roughness=.418, specular=.427)


def _indices(raw):
    return np.fromstring(raw[2:].replace("\nf ", " ").replace("/", " "),
                         dtype=np.int32, sep=" ").reshape(-1, 3, 3)-1


def _blade_uv(p, portal):
    """Parameterise both triangles of each web along its true lower edge.

    In particular, a raking fin above the shutter shifts 584 mm between
    bottom and top. A world-X projection would stripe it diagonally.
    """
    q = p.reshape(-1, 6, 3)
    lo = q[:, :, 2].min(1)
    hi = q[:, :, 2].max(1)
    # The cap fans on R36 are interleaved. They carry no vertical coating.
    keep = (np.ptp(q[:, :3, 2], axis=1)>.001) & (np.ptp(q[:, 3:, 2], axis=1)>.001)
    a = q[keep]
    top = a[:, :, 2] > ((hi[keep]+lo[keep])*.5)[:, None]
    foot = a[:, :, :2]
    x0 = np.where(top[:, :, None], np.inf, foot).min(1)
    x1 = np.where(top[:, :, None], -np.inf, foot).max(1)
    # A horizontal edge may face either sign, so select its longest axis.
    axis = np.argmax(x1-x0, axis=1)
    t = np.take_along_axis(foot, axis[:, None, None], 2)[:, :, 0]
    lower = np.where(top, np.inf, t).min(1)
    upper = np.where(top, t, np.inf).min(1)
    width = np.where(top, -np.inf, t).max(1)-lower
    if (width < .0001).any():
        raise ValueError("Invalid station fin section")
    f = (t-np.where(top, upper[:, None], lower[:, None]))/width[:, None]
    # Use the same pigment family along a blade. Vary slowly by bay and
    # independently at each folded return. Stable across OBJ ordering.
    station = 1 if portal else 0
    centre = (np.where(top, 0., foot[:, :, station]).sum(1)
              / np.maximum(1, (~top).sum(1)))
    section = np.rint(centre*6.25).astype(int)
    lane = (section*11+np.floor(centre*.54).astype(int)*7+np.rint(lo[keep]).astype(int)) % _LANES
    out = np.zeros((*q.shape[:2], 2))
    out[keep, :, 0] = (lane[:, None]+.105+.79*np.clip(f, 0., 1.))/_LANES
    out[keep, :, 1] = (a[:, :, 2]-_BOTTOM)/_HEIGHT
    return keep.repeat(2), out.reshape(-1, 3, 2)


def _sheet_uv(p, folded):
    """Continuous facade chart across the R24 6.306 m strip boundaries."""
    x, d, z = p.transpose(2, 0, 1)
    keep = np.ptp(z, axis=1)>.001
    # Orthogonal returns get true horizontal scale on the end face.
    # Measure a single horizontal edge. Across the full triangle the rake
    # above the shutter is much larger than the short transverse web.
    delta = np.roll(p, -1, axis=1)-p
    edge = delta[np.arange(len(p)), np.abs(delta[:, :, 2]).argmin(axis=1)]
    front = np.abs(edge[:, 0]) < np.abs(edge[:, 1])
    t = np.where(front[:, None], d, x)
    phase = (t+46.21)/6.4 if folded else (t+.137)/7.031
    uv = np.stack((phase, (z-_BOTTOM)/_HEIGHT), axis=2)
    return keep, uv

def _map(root, spec, offset):
    """Touch only the selected face corners, retaining other OBJ records."""
    head, groups, vertices = _station_obj(root, spec)
    positions, tail = head.split("\nvt ", 1)
    coords, normals = tail.split("\nvn ", 1)
    rows = coords.split("\nvt ")
    all_indices = {k: _indices(g) for k, g in groups.items()}
    uv_ids = np.concatenate([idx[:, :, 1].ravel() for idx in all_indices.values()])
    uses = np.bincount(uv_ids, minlength=len(rows))
    counts = {}
    fixings = []
    for material in (FIN, _PORTAL, BACK, FAR):
        if material not in groups:
            continue
        idx = all_indices[material]
        p = vertices[idx[:, :, 0]].round(4)
        p[:, :, 0] -= offset
        if material in (FIN, _PORTAL):
            keep, uv = _blade_uv(p, material == _PORTAL)
        else:
            keep, uv = _sheet_uv(p, material == FAR)
        # Reproject end caps in plan. A vertical projection collapses
        # horizontal cuts to a line, which makes tangent generation unstable.
        caps = np.ptp(p[:, :, 2], axis=1) < .0001
        uv[caps] = p[caps, :, :2]/6.4
        keep |= caps
        target = idx[keep, :, 1].ravel()
        if not (uses[target] == 1).all():
            raise ValueError("Station coating requires per-corner UVs")
        for index, (u, v) in zip(target, uv[keep].reshape(-1, 2)):
            rows[index] = f"{u:.6f} {v:.6f}"
        counts[material] = int(keep.sum())
        if material == FIN and spec["id"] == SHELL:
            # Pick actual narrow vertical blades at street level. Stop at
            # jambs and service apertures, including the existing R20 rail.
            lo, hi = p.min(1), p.max(1)
            sel = ((lo[:, 1] == 10.858) & (hi[:, 1] == 10.858)
                   & (lo[:, 2] == .765) & (hi[:, 2] == 4.076)
                   & (hi[:, 0] < -12.) & (hi[:, 0]-lo[:, 0] < .045))
            fixings = np.unique(np.round(.5*(lo[sel, 0]+hi[sel, 0]), 5)).tolist()
    if not counts.get(FIN):
        raise ValueError("Missing A1 blade geometry")
    # Reconstruct the section text verbatim, including components installed
    # after R41. In particular, leave the station name and all openings alone.
    chart = "\nvt ".join(rows)
    header = positions+"\nvt "+chart+"\nvn "+normals
    obj = header+"".join("\nusemtl "+k+"\n"+raw for k, raw in groups.items())
    path = "meshes/"+spec["id"]+"_r45_oxide.obj"
    (root/path).write_text(obj, encoding="utf8")
    spec["obj_path"] = path
    return counts, fixings


def _hardware(root, scene, centres):
    """Small pressed cleats at the two existing rail heights.

    At the close return, alternate fins have a folded shoe with an exposed
    zinc pin. Recede to one per four beneath the stair gallery.
    """
    mb = MeshBuilder(_FIXINGS)
    f = _Elevation(mb, *ST_CENTER, ST_BRG, FWD, RIGHT)
    count = 0
    last = -100.
    for i, u in enumerate(centres):
        first = u-last > .25
        last = u
        if not first and i % (2 if u < -46. else 4):
            continue
        for z in (.855, 3.985):
            # Stock wraps the existing .044 x .150 m aluminium section.
            box = f.box
            box(u-.0277, u+.0277, 10.855, 10.868, z-.035, z+.035, _BAKED, True)
            for direction in (-1, 1):
                a = u+direction*.024
                box(a-.0025, a+.0025, 10.749, 10.856, z-.032, z+.032, _BAKED, True)
            f.tube((u, 10.867, z), (u, 10.871, z), .0105, FRAME)
            f.tube((u, 10.870, z), (u, 10.876, z), .0067, _ZINC)
            count += 1
    if not count or set(mb.materials_used)-scene["materials"].keys():
        raise ValueError("Missing A1 screen mounts or invalid finish")
    path = "meshes/"+_FIXINGS+".obj"
    mb.export_obj(root/path)
    actor = next(a for a in scene["landmarks"] if a["id"] == SHELL)
    scene["custom_meshes"].append(dict(id=_FIXINGS, obj_path=path, category="prop",
                                     materials=mb.materials_used, source="generated"))
    scene["props"].append(dict(actor, id=_FIXINGS, mesh_id=_FIXINGS, category="props",
                               cast_shadow=False, material=_BAKED, source="generated",
                               tags=["A1_screen_mounts"]))
    return count, mb.triangle_count


def _camera(scene):
    # A street-height check aimed across the wrapped corner at the shutter.
    template = next(c for c in scene["cameras"] if c["id"] == "StationCut")
    station = next(a for a in scene["landmarks"] if a["id"] == SHELL)
    base = np.array(ST_CENTER)+station["position_en_m"][:2]
    aim = base-57.92*np.array(FWD)-10.77*np.array(RIGHT)
    eye = base-61.74*np.array(FWD)-15.83*np.array(RIGHT)
    e, n = aim-eye
    scene["cameras"].append(dict(template, id="StationSkin",
        position_en_m=[float(eye[0]), float(eye[1]), 0.], height_above_surface_m=1.79,
        bearing_deg=degrees(atan2(e, n)) % 360., pitch_deg=degrees(atan2(1.19, hypot(e, n))),
        hfov_deg=73., focus_id=SHELL, description="A1 oxide finish and Hongda shutter return"))


def finish_stationfinish(scene, folder):
    """Re-chart only the two red-screen assets at their current scene paths."""
    if scene.get("r45_stationfinish"):
        return
    if any(c["id"] == "StationSkin" for c in scene["cameras"]):
        raise ValueError("Duplicate StationSkin camera")
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    offset = scene["r20_station"]["offset_u_m"]
    # R20 moves the shell actor. R34 instead bakes that offset into vertices.
    shell, centres = _map(root, specs[SHELL], 0.)
    side, _ = _map(root, specs[_WALL], offset)
    _materials(scene, root)
    mounts, faces = _hardware(root, scene, centres)
    for name in (SHELL, _WALL, _FIXINGS):
        if name not in scene.setdefault("r45_meshes", []):
            scene["r45_meshes"].append(name)
    _camera(scene)
    scene["r45_stationfinish"] = dict(uv_faces={SHELL: shell, _WALL: side},
                                      mounts=mounts, triangles=faces)
