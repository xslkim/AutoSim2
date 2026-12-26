"""R20 station relocation with the existing road, pier and rail datum fixed.

Positions and arrival keys remain in metres along the ORIGINAL ST_CENTER
frame. The station shell, glass and foyer lights are moved by the caller.
This module rebuilds the spans to the new jambs and rekeys the train once.
"""
from math import isfinite
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.ue_scripts.a1_arrival import sample
from . import a1_r15_rail as beam
from . import a1_r17_portal as station


_LO, _HI = -290., 210.


def _tracks(mb, offset):
    """Keep the R17 sleeper and rail chains fixed. Only the platform gap moves."""
    box = beam._box
    box(mb, offset, 0., 7.04, 115., 9.752, .861, station.CAST)
    box(mb, offset, 0., 7.901, 115., 9.1, .119, station.BASE)
    for side in (-1, 1):
        d = side*station.CENTRE
        for i in range(770):
            box(mb, -289.75+i*.6493, d, 8.019, .248, 2.334, .062, station.CAST)
        for sign in (-1, 1):
            rail = d+sign*(station.GAUGE+.07)/2
            for j in range(25):
                u = _LO+10.+20*j
                box(mb, u, rail, 8.08, 20., .144, .025, station.DARK)
                box(mb, u, rail, 8.105, 20., .024, .09, station.FRAME)
                box(mb, u, rail, station.TOR-.045, 20., .07, .045, station.NICKEL)
        box(mb, -40., side*.218, 8.022, 500., .402, .186, station.DARK)
        box(mb, -40., side*.229, 8.208, 500., .393, .023, station.NICKEL)
        for a, b in ((_LO, offset-60.23), (offset+60.23, _HI)):
            for r, z, w, h, mat in ((4.214, 8.02, .821, .23, station.CAST),
                                    (3.852, 8.25, .056, .013, station.WARN),
                                    (4.601, 8.588, .19, .103, station.DARK),
                                    (4.579, 8.69, .218, .031, station.STEEL)):
                box(mb, (a+b)*.5, side*r, z, b-a, w, h, mat)
            for u in np.arange(a+1.47, b-.05, 4.2):
                box(mb, u, side*4.569, 8.343, .078, .225, .261, station.FRAME)
                box(mb, u, side*4.214, 8.248, .028, .689, .009, station.BASE)


def _wind_screens(mb):
    """Short walkway returns behind the jambs, below the station lettering.

    The tail sits inside the station during dwell, but the oblique crossing
    camera can see through the open portal. Line the approach stairs with
    acoustic panels to cover the last few metres of the service balustrade.
    Keep both track envelopes and the stair treads clear.
    """
    lo, hi = -64.4, -57.505
    mid, length = (lo+hi)/2, hi-lo
    for sign in (-1, 1):
        beam._box(mb, mid, sign*3.733, 8.02, length, .064, 3.921, station.RECESS)
        for k in range(6):
            u = lo+.039+(length-.078)*k/5
            beam._box(mb, u, sign*3.731, 8.02, .078, .121, 3.952, station.FRAME)
        for z, h in ((8.021, .195), (9.415, .064), (11.871, .109)):
            beam._box(mb, mid, sign*3.734, z, length, .102, h, station.NICKEL)


def _bridge(offset):
    mb = MeshBuilder(station.BRIDGE)
    # Draw the station-dependent details in the new local frame first.
    # Countertranslate all supports *and* outer abutments. R15 recomputes
    # soffit camber between the new bearings, rather than stretching piers.
    for a, b, piers in beam._SPANS:
        start = a-offset if a < 0 else a
        end = b-offset if b > 0 else b
        beam._deck(mb, start, end, tuple(p-offset for p in piers))
    station._open_bridge(mb)
    station._portals(mb)
    station._interior(mb)
    station._equipment(mb)
    _wind_screens(mb)
    de, dn = (v*offset for v in station.FWD)
    mb._verts[:] = [(e+de, n+dn, z) for e, n, z in mb._verts]

    # Return to fixed world coordinates. Pier collars, drains, street-side
    # cabinets, footings and the sign backs retain their exact R15 vertices.
    for _, _, piers in beam._SPANS:
        for u in piers:
            beam._pier(mb, u)
    beam._equipment(mb)
    _tracks(mb, offset)
    station._check(mb)
    return mb


def _arrival(previous, offset):
    # The rear cab must remain on the unchanged north approach at reset.
    # A direct translation of the old start would put it 6.68 m off the deck.
    half = previous["length_m"]*.5
    first = max(_LO+2.+round(half), -228.+offset)
    spec = dict(previous, start_u=first, stop_u=offset-.35, station_offset_u=offset)
    if (first-half <= _LO or abs(spec["stop_u"]-offset)+half >= 57.5
            or not np.isclose(spec["rail_z_m"], station.TOR)
            or not np.isclose(spec["right_m"], station.CENTRE)
            or not np.isclose(spec["gauge_m"], station.GAUGE)):
        raise ValueError("R20 train and track limits do not match")
    u0 = sample(spec, 0.)[0]
    return spec, [*beam._xy(u0, spec["right_m"]), spec["rail_z_m"]]


def finish_alignment(scene, folder, offset=-12.70):
    """Rebuild only the bridge mesh and set the incoming actor's phase-zero pose."""
    if not isfinite(offset) or not -16. <= offset <= 0.:
        raise ValueError("R20 offset must stay between -16 and 0 m")
    row = next(m for m in scene["custom_meshes"] if m["id"] == station.BRIDGE)
    spec, position = _arrival(scene["r17_metro"], offset)
    actor = next(a for a in scene["props"] if a["id"] == spec["id"])
    mb = _bridge(offset)
    missing = set(mb.materials_used)-scene["materials"].keys()
    if missing:
        raise ValueError(f"Missing R20 viaduct materials: {sorted(missing)}")
    path = "meshes/yizhuang_viaduct_r20.obj"
    mb.export_obj(Path(folder)/path)
    row.update(obj_path=path, materials=mb.materials_used)
    scene["r17_metro"] = spec
    actor["position_en_m"] = position
    ids = scene.setdefault("r20_meshes", [])
    if station.BRIDGE not in ids:
        ids.append(station.BRIDGE)
