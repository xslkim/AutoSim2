"""Daylit R52 rail portal at Rongjing East Street's A1 entrance.

The existing skylight lights the track but R34's outward-facing panes have
no inner face in UE's one-sided glass shader. Fit a second leaf inside each
unit and a splayed reflector in the existing well. P02b and P03a constrain
the band of light, not the hidden construction. All sizes are estimates in
the station frame. No new lamps, emissive material or camera-facing planes.
"""
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r15_rail import _box, _xy
from .a1_r15_station import LINTEL, PANES, SHELL, _texture
from .a1_r17_portal import _check
from .a1_r34_skylight import LIGHT

_LINER = "R52_PortalLiner"
_LEAF = "R52_PortalGlass"
_SKY = "r52_roof_inside"
_BLADE = "r52_splayed_aluminium"
_JOINT = "r52_folded_joint"
_LIP = "r52_satin_lip"
_CUTS = (-60.138, -59.34, -56.2, -53.39, -50.58, -48.14, -48.069)


def _materials(scene, root):
    mats = scene["materials"]
    for key, color, metal, rough in (
        (_BLADE, [.832, .857, .854], .421, .228),
        (_JOINT, [.191, .235, .249], .383, .382),
        (_LIP, [.618, .663, .677], .557, .282),
    ):
        mats[key] = dict(mats["igu_spacer_silver"], base_color=color, metallic=metal,
                         specular=.493, roughness=rough, emissive_strength=0.)

    # R15 used the same dark, flat tint on all ten apertures. A low-iron
    # coating with a shallow pressure bow picks up the bright street at an
    # oblique angle. Keep the actual internal lights and dark rear wall.
    y, x = np.mgrid[:256, :256].astype("f")
    u, v = np.pi*(x+.5)/256., np.pi*(y+.5)/256.
    nx = .013*np.sin(2.*u)*np.sin(v)**2+.0026*np.sin(8.*v+.5*u)
    ny = .008*np.sin(2.*v)*np.sin(u)**2+.0021*np.sin(5.*v+.73*u)
    nrm = np.stack((nx, ny, np.sqrt(1.-nx*nx-ny*ny)), axis=2)
    normal = _texture(scene, root, "r52_lintel_normal", 127.5*(1.+nrm))
    mats[LINTEL] = dict(mats[LINTEL], base_color=[.716, .784, .792], opacity=.527,
                       specular=.776, metallic=.394, roughness=.097,
                       normal_texture_id=normal, uv_scale=[1., 1.])
    # The outward leaf stays in R34. Each surface is visible from one side
    # only, including on importers that honour the material's two-sided bit.
    mats[LIGHT] = dict(mats[LIGHT], two_sided=False)
    mats[_SKY] = dict(mats[LIGHT], base_color=[.816, .874, .899],
                      specular=.571, metallic=.081, roughness=.171,
                      opacity=.224, normal_texture_id=None)


def _roof(solid, panes):
    """Fit the underside of the sealed units between the R34 glazing bars."""
    for lo, hi in zip(_CUTS, _CUTS[1:]):
        for j in range(4):
            a, b = ((j-2)*2.32+.035, (j-1)*2.32-.035)
            corners = ((lo+.006, a), (hi-.006, a), (hi-.006, b), (lo+.006, b))
            # (along, right, up) is left handed, so these normals face down.
            panes.add_quad(*((*_xy(u, d), 12.831) for u, d in corners), _SKY,
                           uvs=((0., 0.), (1., 0.), (1., 1.), (0., 1.)))
    # Return the light through the lower mouth of the R34 well. The top
    # edge sits inside the existing 4.72 m parapet and remains open to sky.
    low = ((-59.712, -3.49), (-49.17, -3.49), (-49.17, 3.49), (-59.712, 3.49))
    high = ((-60.127, -4.591), (-48.091, -4.591), (-48.091, 4.591), (-60.127, 4.591))

    def at(ring, i, t, z):
        start, end = ring[i], ring[(i+1) % 4]
        u, d = (a+(b-a)*t for a, b in zip(start, end))
        return (*_xy(u, d), z)

    for i, count in enumerate((10, 7, 10, 7)):
        for j in range(count):
            lo, hi = j/count, (j+1)/count
            for a, b, key in ((lo, hi-.0017, _BLADE), (hi-.0017, hi, _LIP)):
                solid.add_quad(at(low, i, a, 12.899), at(low, i, b, 12.899),
                               at(high, i, b, 15.209), at(high, i, a, 15.209), key)
    # Fold the inner rim. All cross members remain higher than R17's
    # bottom chord, and no roof member enters the swept vehicle envelopes.
    for side in (-1., 1.):
        _box(solid, -54.441, side*3.49, 12.864, 10.58, .063, .051, _LIP)
        _box(solid, -54.109, side*4.639, 15.191, 12.045, .133, .058, _BLADE)
    for u in (-59.712, -49.17):
        _box(solid, u, 0., 12.864, .062, 6.968, .049, _LIP)
    for u in (-57.77, -54.795, -51.985, -49.36):
        _box(solid, u, 0., 12.677, .067, 9.36, .147, _JOINT)
        _box(solid, u, 0., 12.659, .086, 9.362, .023, _LIP)
    for d in (-3.46, -1.16, 1.16, 3.46):
        for a, b in zip(_CUTS[1:-2], _CUTS[2:-1]):
            _box(solid, .5*(a+b), d, 12.769, b-a-.232, .054, .059, _JOINT)
            _box(solid, .5*(a+b), d, 12.753, b-a-.241, .035, .018, _LIP)


def _transom(solid):
    """Recessed sills, folded cover beads and a drip below the girder."""
    for i in range(-4, 5):
        d = i*1.17
        # The existing main extrusion is 110 mm wide. Fold a lighter cap
        # over its face only, keeping the dark gaskets and every aperture.
        _box(solid, -60.657, d, 4.411, .019, .043, 1.827, _LIP)
        _box(solid, -60.669, d+.014, 4.422, .009, .011, 1.804, _BLADE)
        for z in (4.442, 6.175):
            _box(solid, -60.674, d, z, .022, .049, .032, _JOINT)
    for lo, hi in ((-5.14, -4.738), (4.738, 5.14),
                   *((1.17*i+.058, 1.17*(i+1)-.058) for i in range(-4, 4))):
        t = .5*(lo+hi)
        w = hi-lo
        # The existing spacer is just 3 mm from the glazing. Fit these
        # sloping metal returns inside the 1.36 m deep recess instead.
        for reverse, (a, b, z, top) in enumerate((
            (-60.535, -60.193, 4.426, 4.497),
            (-60.532, -60.289, 6.211, 6.166),
        )):
            pts = [(*_xy(u, d), h) for u, d, h in (
                (a, hi-.011, z), (b, hi-.011, top),
                (b, lo+.011, top), (a, lo+.011, z))]
            solid.add_quad(*pts, _LIP, flip=bool(reverse))
        _box(solid, -60.191, t, 4.409, .013, w-.022, .091, _JOINT)
        _box(solid, -60.531, t, 4.417, .019, w-.021, .013, _BLADE)
    # Break the sill and cover into paired sections. Stay below the
    # existing R48 haunch and above the entrance grille and line sign.
    for z in (4.306, 6.287):
        for i in range(4):
            d = (i-1.5)*2.34
            _box(solid, -60.678, d, z, .043, 2.327, .039, _LIP)
            _box(solid, -60.699, d, z+.031, .028, 2.331, .011, _BLADE)
            if z < 5.:
                for s in (-1., 1.):
                    _box(solid, -60.702, d+.779*s, z+.006, .007, .086, .012, _JOINT)


def _camera(scene, station):
    ref = next(c for c in scene["cameras"] if c["id"] == "StationCut")
    eye = np.asarray(_xy(-95., 25.5))
    dx, dy = np.asarray(_xy(-60.58, 0.))-eye
    e, n = eye+station["position_en_m"][:2]
    scene["cameras"].append(dict(ref, id="RailPortal", focus_id=SHELL,
        position_en_m=[float(e), float(n), 0.], height_above_surface_m=2.38,
        bearing_deg=degrees(atan2(dx, dy)) % 360.,
        pitch_deg=degrees(atan2(9.64-2.38, hypot(dx, dy))), hfov_deg=33.73,
        description="A1 skylight, incoming tracks and clerestory below the girder"))


def finish_portal(scene, folder):
    """Add two small independent meshes in the R20 shifted station frame."""
    if scene.get("r52_portal"):
        return
    if any(c["id"] == "RailPortal" for c in scene["cameras"]):
        raise ValueError("Duplicate RailPortal camera")
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    for key in (LIGHT, LINTEL):
        if [k for k, m in specs.items() if key in m["materials"]] != [PANES]:
            raise ValueError("Expected exclusive station glass: "+key)
    if scene.get("r34_skylight", {}).get("panels") != 24:
        raise ValueError("R52 requires the R34 roof opening")
    station = next(a for a in scene["landmarks"] if a["mesh_id"] == SHELL)
    root = Path(folder)
    _materials(scene, root)
    solid, panes = MeshBuilder(_LINER), MeshBuilder(_LEAF)
    _roof(solid, panes)
    _transom(solid)
    for mesh in (solid, panes):
        _check(mesh)
        if mesh.name in specs or len(mesh.materials_used) > 64:
            raise ValueError("Invalid R52 portal mesh "+mesh.name)
        if any(scene["materials"][k]["translucent_glass"] != (mesh is panes)
               for k in mesh.materials_used):
            raise ValueError("Mixed R52 translucency")
        rel = f"meshes/{mesh.name}.obj"
        mesh.export_obj(root/rel)
        scene["custom_meshes"].append(dict(id=mesh.name, obj_path=rel, category="prop",
            materials=mesh.materials_used, source="generated"))
        scene["props"].append(dict(station, id=mesh.name, mesh_id=mesh.name,
            category="props", material=mesh.materials_used[0], material_overrides={},
            cast_shadow=mesh is solid, source="generated", tags=["A1_portal"]))
        scene["r09_import_normals"].append(mesh.name)
        scene.setdefault("r52_meshes", []).append(mesh.name)
    scene["nanite_meshes"].append(_LINER)
    _camera(scene, station)
    scene["r52_portal"] = dict(inner_lights=panes.triangle_count//2,
        liner_triangles=solid.triangle_count, transom_lights=10,
        train_clearance_checked=True, new_lamps=0)
