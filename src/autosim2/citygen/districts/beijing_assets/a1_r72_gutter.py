"""S11 Hongda approach. Edge joint, worn repairs and paired ironwork.

All positions are visual estimates. The three inlet pairs sit in the existing
cycle lane on the unbent side of the crossing. Modify only the road's shaded
surface and leave the zebra, actual kerb edge and guided path unchanged.
"""

from pathlib import Path

import numpy as np
from PIL import Image

from ...mesh_builder import MeshBuilder
from .a1_r28_hongda import _at, _drain
from .a1_r31_paving import _CUT, _DOMAIN, _HD, _RUN
from .a1_r34_wear import _load, _ramp
from .a1_r65_roadpatina import _repack
from .a1_r10_hongda import ORIGIN
from .roads_streetscape import HD_BRG, _line_point

_INLETS = (-96.8, -68.5, -39.6)
_ID = "R72_HongdaDrain"


def _binder(rgb, rough):
    cut, length, h = _CUT[_HD]
    half = _DOMAIN[_HD][2]
    grid = (np.arange(2*_RUN, dtype="f")+.5)*length/_RUN + cut-length
    sl = slice(*np.searchsorted(grid, (-142., -27.)))
    x = grid[None, sl]
    d = (np.arange(h, dtype="f")[:, None]+.5)*2.*half/h-half
    rng = np.random.default_rng(72017)
    def grains(stride):
        knots = np.arange(-143., -25.+stride, stride)
        return np.interp(x, knots, rng.standard_normal(len(knots))).astype("f")
    # The paving edge wanders from the long painted stripe. Widen only at
    # two shallow repairs and let half of the second seam disappear in wear.
    base = 8.12+.16*grains(10.3)+.052*grains(.72)+.019*grains(.128)
    width = .054+.019*np.clip(grains(.84), -1., 2.)
    w = np.abs(d-base)
    veil = _ramp((x+141.)/8.)*_ramp((-x-28.)/6.)
    seed = rng.standard_normal((h, sl.stop-sl.start)).astype("f")
    seal = np.exp(-(w/width)**2)*np.clip(.73+.17*grains(2.6)+.095*seed, .13, 1.)
    dust = np.exp(-((d-9.96)/.24)**2)*np.clip(.64+.22*grains(2.8)+.17*seed, 0., 1.3)
    shade = np.zeros_like(d+x)
    for t in _INLETS:
        lip = np.maximum(abs(x-t)-.93, abs(d-9.764)-.208)+.015*seed
        shade += np.exp(-(np.maximum(lip, 0.)/.085)**2)
        dust += .68*np.exp(-((x-t+1.12)/.51)**2 - ((d-9.86)/.13)**2)
    scar = np.zeros_like(shade)
    for t, span, reach in ((-107.94, .81, 8.52), (-79.33, 2.24, 8.16),
                            (-53.2, .73, 9.21), (-48.8, .42, 8.73)):
        lip = np.maximum(abs(x-t)-span, reach-d)+.019*seed
        scar += .35*_ramp((.04-lip)/.073)+.88*np.exp(-(lip/.067)**2)
    trace = np.exp(-((d-base-.22-.038*grains(.66))/.068)**2)
    trace *= _ramp((.39+grains(2.1))*.81)
    region = veil*_ramp((d-7.59)/.18)
    film = region*(.92*seal+.39*trace+.81*scar+1.24*shade)
    grit = region*dust
    offset = region*_ramp((d-base)/.26)*(1.9+.36*seed)
    for ch, weight in zip(rgb.transpose(2,0,1), (10.8, 7.7, 3.8)):
        raw = ch[:, sl]
        raw[:] = np.rint(np.clip(raw - 20.*film + offset + weight*grit, 0, 255))
    r = rough[:, sl]
    r[:] = np.rint(np.clip(r - 27.*film + 15.*grit, 0, 255))
    return int((film>.25).sum())


def finish_gutter(scene, folder):
    if scene.get("r72_gutter") or not scene.get("r71_showcourt"):
        return
    root = Path(folder)
    mat = scene["materials"][_HD]
    source = {tex["id"]: tex for tex in scene["textures"]}
    fields = ("texture_id", "roughness_texture_id")
    data = [_load(root, source[mat[key]], _HD, mode) for key, mode in zip(fields, ("RGB", "L"))]
    changed = _binder(*data)
    for key, pixels, tag in zip(fields, data, ("base", "rough")):
        tex = source[mat[key]]
        name = "r72_hongda_" + tag
        path = "textures/" + name + ".png"
        Image.fromarray(_repack(pixels)).save(root/path, compress_level=1)
        if any(tex["id"] in m.values() for m in scene["materials"].values() if m is not mat):
            raise ValueError("Shared Hongda road map")
        tex.update(id=name, path=path)
        mat[key] = name
    mb = MeshBuilder(_ID)
    for t in _INLETS:
        for sign in (-1., 1.):
            _drain(_at(mb, t+.451*sign, 1., -.236))
    path = "meshes/"+_ID+".obj"
    mb.export_obj(root/path)
    scene["custom_meshes"].append(dict(id=_ID, obj_path=path, category="prop",
                                       materials=mb.materials_used, source="generated"))
    src = next(a for a in scene["props"] if a["mesh_id"] == "R28_Hongda")
    scene["props"].append(dict(src, id=_ID, mesh_id=_ID, tags=["Hongda", "R72"], material_overrides={}))
    scene.setdefault("r72_meshes", []).append(_ID)
    base = next(c for c in scene["cameras"] if c["id"] == "Flyover")
    x, y = _line_point(ORIGIN, HD_BRG, -101.4, 7.07)
    scene["cameras"].append(dict(base, id="Inlet", position_en_m=[x, y, 0.],
        bearing_deg=HD_BRG+18.9, pitch_deg=-13.62, hfov_deg=74.1, focus_id=_ID,
        height_above_surface_m=1.47, description="Southbound kerb, cast inlets and repaired seam"))
    scene["r72_gutter"] = dict(estimated=True, inlets_t_m=list(_INLETS),
                               pixels=changed, triangles=mb.triangle_count)
