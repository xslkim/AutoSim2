"""Showroom service bay, repaired sawcuts and a dormant winter verge.

The two small swards and the concrete pad are the three original R11 boxes.
All wear is synthesized in metres and registered to the original parking
grid, fence and sign bases. No additional surface over the wheel contacts.
"""
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r06_surfaces import _normal, _field
from .a1_r11_showroom import _Street
from .a1_r13_mall import _retain
from .a1_r15_station import _texture
from .a1_r44_docks import _signatures

_BUILDING = "beijing_etown_buildings"
_GROUND = "R73_SalesPad"
_PAD, _TURF = "r73_sales_pad", "r73_winter_verge"
_EDGES = ((-114.57, -97.3), (-87.87, -24.35))


def _material(scene, root, name, rgb, heights, rough):
    mats = scene["materials"]
    mats[name] = dict(mats["concrete_light"], uv_scale=[1., 1.],
                      texture_tint_linear=[1., 1., 1.], specular=.222,
                      texture_id=_texture(scene, root, name+"_rgb", rgb, True),
                      normal_texture_id=_texture(scene, root, name+"_nrm", _normal(heights, .51)),
                      roughness_texture_id=_texture(scene, root, name+"_r",
                                                   np.repeat(rough[:, :, None], 3, axis=2)))


def _concrete(scene, root, rng):
    w, h = 2048, 1024
    x = (np.arange(w, dtype="f")[None, :]+.5)*44.646/w-85.843
    d = (np.arange(h, dtype="f")[:, None]+.5)*15.679/h-31.6535
    grain = rng.standard_normal((h, w), dtype="f")
    cloud = _field(rng, w, h, 18, 7)
    patches = _field(rng, w, h, 133, 42)
    rub = _field(rng, w, h, 334, 184)
    # Concrete pour joints, material variation across batches and crumbled edges.
    u = (x+85.55)/3.1
    v = (d+31.02)/4.60
    joint = np.minimum(abs(u-np.round(u))*3.1, abs(v-np.round(v))*4.6)
    line = np.exp(-(joint/.018)**2)
    chip = np.exp(-(joint/.071)**2)*np.clip(.38*grain+.72*patches, 0., 1.)
    pour = rng.normal(0., 3., (7, 19)).astype("f")[np.floor(v).astype(int)+1,
                                                  np.floor(u).astype(int)+1]
    # Each bay has independent approach arcs, more faintly visible in the aisle.
    tyres = np.zeros_like(cloud)
    spots = np.zeros_like(cloud)
    for t in (-84., -80.9, -77.8, -74.7, -71.6, -68.5, -65.4, -62.3, -59.2, -56.1, -53., -49.9):
        sl = slice(*np.searchsorted(x[0], (t-3., t+3.)))
        tail = np.maximum(0., -22.31-d)
        offset = x[:, sl]-t+rng.uniform(-.09, .09)+rng.uniform(-.019, .019)*(d+20.)
        offset = offset+rng.uniform(-.17, .16)*tail**2
        tread = (abs(offset)-.795)/.154
        tyres[:, sl] += np.exp(-tread**2)*rng.uniform(.4, .95)*np.exp(-((d+20.6)/4.25)**4)
        for _ in range(4):
            a = (x[:, sl]-t-rng.uniform(-.55, .55))/rng.uniform(.08, .26)
            b = (d+rng.uniform(17.96, 20.49))/rng.uniform(.095, .31)
            spots[:, sl] += np.exp(-np.maximum(a*a+b*b+.43*rub[:, sl], 0.))*rng.uniform(.4, 1.)
    tyres += .46*np.exp(-((abs(d+25.8+.29*np.sin(.28*x))-.83)/.3)**2)
    stains = np.clip(tyres*(1.+.25*rub)+1.64*spots, 0., 2.4)
    silt = np.exp(-abs(d+15.975)*2.6)*np.clip(1.+.29*patches, 0., 1.4)
    tone = (pour+4.*cloud+3.4*patches+5.5*grain+2.4*rub-34.*line
            -20.*chip-14.9*stains-22.*silt)
    rgb = tone[..., None]+np.array([142., 140., 135.], dtype="f")
    heights = .035*grain+.021*rub-.27*line-.08*chip
    rough = 191.+11.*cloud+6.*grain+13.*line-18.*stains
    _material(scene, root, _PAD, rgb, heights, rough)


def _verge(scene, root, rng):
    w, h = 2048, 256
    fine = rng.standard_normal((h, w), dtype="f")
    blade = _field(rng, w, h, 1512, 57)
    moss = _field(rng, w, h, 24, 3)
    dry = _field(rng, w, h, 83, 12)
    clump = _field(rng, w, h, 294, 53)
    v = (np.arange(h, dtype="f")[:, None]+.5)/h
    edge = np.exp(-19.*np.minimum(v, 1.-v))
    lawn = np.clip(.67+.19*moss+.11*dry+.14*clump-.76*edge, 0., 1.)
    needle = np.clip(.64*blade+.29*fine+.21*clump-.29, 0., 1.)
    litter = np.clip(needle+.12*dry+.21*clump, 0., 1.)
    tone = 8.1*moss+6.2*clump+7.2*fine+6.4*blade-23.*edge
    rgb = (np.array([83., 68., 49.], dtype="f")+tone[..., None]
           + lawn[..., None]*np.array([-16., 18., 2.], dtype="f")
           + litter[..., None]*np.array([63., 43., 18.], dtype="f"))
    height = .068*fine+.053*blade+.29*needle+.3*lawn+.069*dry
    _material(scene, root, _TURF, rgb, height, 211.+8.2*fine+8.*dry)


def _boxes(m, replacement):
    box = _Street(m).box
    box(-63.52, -23.814, .083, 44.646, 15.679, .083,
        _PAD if replacement else "concrete_light", uv=4.6)
    for a, b in _EDGES:
        box(.5*(a+b), -15.242, .154, b-a, 1.362, .054,
            _TURF if replacement else "median_grass")
    if not replacement:
        return
    # One metric chart for all numbered bays. The turf tiles every 10.896 m.
    for key, faces in m._faces_by_mat.items():
        for ti in {ti for tri in faces for _, ti, _ in tri}:
            u, v = m._uvs[ti-1]
            m._uvs[ti-1] = ((u*4.6/44.646, v*4.6/15.679) if key == _PAD
                            else (u*2.5/10.896, v*2.5/1.362))


def finish_salespad(scene, folder):
    if scene.get("r73_salespad") or not scene.get("r71_showcourt"):
        return
    root = Path(folder)
    before = MeshBuilder()
    _boxes(before, False)
    old = _signatures(before)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _BUILDING)
    facade = MeshBuilder(_BUILDING)
    _retain(facade, (root/spec["obj_path"]).read_text("utf8"), old)
    if sum(old.values()) or before.triangle_count != 30:
        raise ValueError("Missing R11 forecourt")
    if set(facade.materials_used) != set(spec["materials"]):
        raise ValueError("Unexpected change to the facade slots")
    facade._faces_by_mat = {k: facade._faces_by_mat[k] for k in spec["materials"]}
    path = "meshes/R73_ForecourtFacade.obj"
    facade.export_obj(root/path)
    spec["obj_path"] = path
    rng = np.random.default_rng(73056)
    _concrete(scene, root, rng)
    _verge(scene, root, rng)
    surface = MeshBuilder(_GROUND)
    _boxes(surface, True)
    path = "meshes/"+_GROUND+".obj"
    surface.export_obj(root/path)
    scene["custom_meshes"].append(dict(id=_GROUND, category="prop", materials=surface.materials_used,
                                       obj_path=path, source="generated"))
    model = next(a for a in scene["props"] if a["mesh_id"] == "R71_ShowCourt")
    scene["props"].append(dict(model, id=_GROUND, mesh_id=_GROUND, material=_PAD,
                               tags=["Hongda", "R73_Forecourt"], material_overrides={}))
    changed = scene.setdefault("r73_meshes", [])
    if _BUILDING not in changed:
        changed.append(_BUILDING)
    changed.append(_GROUND)
    for k in ("r09_import_normals", "nanite_meshes"):
        scene[k].append(_GROUND)
    scene["r73_salespad"] = dict(faces=surface.triangle_count, bays=12, estimated=True,
                                 elevation_m=.166, strips=list(_EDGES))
