"""Independent roof, curtain-wall and far campus details for Rongjing East St.

The silhouettes are inferred architectural details, not surveyed roof plans.
All offsets refer to the existing GR / northwest tower axes in buildings.py.
"""
from pathlib import Path
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, ST_BRG, _line_point


_ID = "R18_Skyline"
_ZINC, _SHADE, _SILL = "r12_satin", "portal_metal_dark", "r05_cabinet"


class _Frame:
    """Rotate a local (along, out) frame around the four elevations."""

    def __init__(self, mb, s, r, bearing):
        self.mb = mb
        self.centre = _line_point(RJ_ORIGIN, RJ_BRG, s, r)
        self.bearing = bearing

    def point(self, u, v, z):
        return (*_line_point(self.centre, self.bearing, u, v), z)

    def box(self, x, y, z, l, w, h, mat):
        self.mb.add_box(*self.point(x, y, z), l, w, h, mat,
                        bearing_deg=self.bearing, bottom=True, uv_scale_m=3.9)

    def plant(self, x, y, z, l, w, h, skin):
        # Narrow curb, a weathered service enclosure and an overhanging drip.
        self.box(x, y, z, l+.18, w+.18, .27, _SHADE)
        self.box(x, y, z+.27, l, w, h-.41, skin)
        self.box(x, y, z+h-.14, l+.4, w+.4, .14, _SILL)
        for side in (-1, 1):
            edge = y+side*w*.5
            self.box(x, edge+side*.024, z+.49, l-.8, .068, h-.9, _SHADE)
            for i in range(4):
                self.box(x, edge+side*.1, z+.52+(h-.97)*i/4, l-.76, .13, .075, _ZINC)
            for u in (-.2, .2):
                self.box(x+l*u, edge+side*.104, z+.42, .105, .22, h-.64, skin)


def _vents(frame, span, edge, top, rng):
    """Top-hinged glass, clear of both the R13 floor courses and older piers."""
    floors = round((top-7.2)/3.85)
    pitch = span/24
    step = (top-7.2)/floors
    mullions = round(span/4)
    posts = [span*(i/mullions-.5) for i in range(1, mullions)]
    belts = [(7.2+f*(top-7.2), 10.45+f*(top-7.2)) for f in (.36, .70)]
    belts += [(6.65+10.5*k, 7.35+10.5*k) for k in range(1, 11)]
    for k in range(1, floors):
        z = 7.2+k*step+1.03
        if any(z < b and z+1.46 > a for a, b in belts):
            continue
        for i in range(1, 23):
            x = (i-11.5)*pitch
            half = pitch*.5-.135
            if (abs(x)+half > span*.5-1.37 or
                    abs(abs(x)-span*.175) < .65+half or
                    min(abs(p-x) for p in posts) < half+.12 or rng.random() > .118):
                continue
            out = rng.uniform(.19, .33)
            a, b = x-half, x+half
            frame.mb.add_quad(frame.point(a, edge+out, z), frame.point(b, edge+out, z),
                              frame.point(b, edge+.015, z+1.41), frame.point(a, edge+.015, z+1.41),
                              "window_dark_glass" if rng.random() < .7 else "r12_lens")
            frame.box(x, edge+out, z-.033, 2*half+.035, .073, .08, _ZINC)
            frame.box(x, edge+.016, z+1.38, 2*half+.035, .063, .064, _SHADE)


def _gr(mb, index, s, r, length, width, h):
    frame = _Frame(mb, s, r, ST_BRG)
    rng = Random(180260+index)
    # Recessed lantern roof is 75 cm below the top of the perimeter beam.
    roof = h-.75
    if index == 0:
        frame.plant(-10.9, 2.6, roof, 8.6, 14., 3.7, _ZINC)
        frame.plant(-6., 12.2, roof, 13., 3.25, 2.25, _SILL)
    elif index == 1:
        frame.plant(-3., 11.65, roof, 21.8, 4.65, 2.81, _SILL)
        frame.plant(11.2, 4., roof, 5.8, 13., 2.07, _ZINC)
    else:
        frame.plant(-11., -3., roof, 7.8, 16., 3.92, "office_facade_dark")
        frame.plant(2.5, -10., roof, 14., 5., 2.71, _ZINC)

    for face in range(4):
        frame.bearing = ST_BRG+face*90.
        span, edge = (width, length/2) if face % 2 else (length, width/2)
        _vents(frame, span, edge, h-9., rng)
        # A dark mechanical intake, vertical screens and a horizontal
        # sun-breaker distinguish the three siblings behind the station.
        for bay in (-1, 0, 1):
            a, b = (.175*span+.66, .5*span-1.39) if bay else (-.175*span+.66, .175*span-.66)
            x, w = bay*(a+b)/2, b-a
            frame.box(x, edge+.49, h-9.59, w, .23, .21, _SHADE)
            if index == 0 and bay:
                for j in range(2):
                    frame.box(x, edge-.96, h-6.2+j*2.6, w, .52, .19, _ZINC)
            elif index == 1:
                for j in range(6):
                    frame.box(x+w*((j+.5)/6-.5), edge-.77, h-8.24, .165, .91, 6.78, _SILL)
            else:
                frame.box(x, edge-1.15, h-8.19, w, .14, 6.67, _SHADE)
                for j in range(9 if index == 0 else 5):
                    frame.box(x, edge-.76, h-7.9+j*(.73 if index == 0 else 1.4),
                              w, .74, .185 if index == 0 else .29, _ZINC if index == 0 else _SILL)
            if index == 2:
                frame.box(x, edge+.53, h-1.42, w, .19, 1.18, _ZINC)
            if index == 1 and not bay:
                frame.box(x, edge+.36, h-.022, w, .89, .23, _SILL)
        # Flush metal inner edges return to the glass at each refuge floor.
        for side in (-1, 1):
            x = side*(.175*span-.49)
            z = 7.2
            for stop in (7.2+.36*(h-16.2), 7.2+.70*(h-16.2), h-9.6):
                if index != 0:
                    frame.box(x, edge+.521, z, .254, .116, stop-z, _ZINC if index == 2 else _SILL)
                z = stop+3.25


def _northwest(mb, s, r, h, handed):
    frame = _Frame(mb, s, r, RJ_BRG)
    # Keep the existing 21.12 x 12.88 m central penthouse clear.
    frame.plant(handed*16.2, 3.2, h+.2, 7.3, 14.7, 3.87 if handed > 0 else 2.78, _ZINC)
    frame.plant(-handed*4.2, 10., h+.2, 14.7, 4.8, 2.34, _SILL)
    frame.box(0., 0., h+3.6, 21.7, 13.35, .24, _ZINC)
    for side in (-1, 1):
        frame.box(0., side*6.51, h+.84, 16.3, .18, 2.12, _SHADE)
        for i in range(6):
            frame.box(0., side*6.66, h+1.+.32*i, 16.35, .19, .1, _ZINC)
        for j in range(7):
            centre = (j-3)*44/7
            frame.box(centre, side*14.31, h-.66, 5.38, .54, .21, _SHADE)
            if handed > 0 and j in (1, 2, 4, 5):
                frame.box(centre, side*14.01, h+.2, 5.57, .52, .68, _ZINC)
                frame.box(centre, side*14.14, h+.88, 5.57, .8, .13, _SILL)


# Low infill between the R09 parcels at the far ends of the two corridors.
# Leave both road axes (including Hongda's bend) and the rail reserve open.
_INFILL = ((573, -94, 43, 29, 5), (588, 77, 40, 25, 6),
           (210, 323, 23, 32, 4), (132, 562, 42, 35, 5),
           (207, -509, 32, 38, 4), (-369, 85, 47, 26, 6))


def _campus(mb):
    for i, (s, r, l, w, n) in enumerate(_INFILL):
        frame = _Frame(mb, s, r, RJ_BRG)
        skin = ("office_facade_light", "white_plaster_aged", "office_facade_warm")[i % 3]
        frame.box(0., 0., -.065, l, w, 4.265, "office_facade_dark")
        z = 4.2
        for _ in range(n-1):
            frame.box(0., 0., z, l+.29, w+.29, 1.35, skin)
            frame.box(0., 0., z+1.35, l-.34, w-.34, 2.45, "bj_office_window_glass")
            z += 3.8
        frame.box(0., 0., z, l+.51, w+.51, .87, _SILL)
        frame.box(-l*.19, w*.11, z+.87, l*.35, w*.28, 2.49, _ZINC)
        frame.box(l*.26, 0., -.061, l*.13, w+.72, z+.741, skin)


def finish_skyline(scene, folder):
    """Append a single opaque attachment mesh. Original actors/slots stay intact."""
    if any(row["id"] == _ID for row in scene["custom_meshes"]):
        return
    mb = MeshBuilder(_ID)
    _gr(mb, 0, 272., 258., 36., 32., 106.)
    _gr(mb, 1, 316., 96., 36., 32., 114.)
    _gr(mb, 2, 102., 224., 34., 30., 96.)
    _northwest(mb, 94., -62., 68., 1)
    _northwest(mb, -48., -60., 66., -1)
    _campus(mb)
    missing = set(mb.materials_used)-scene["materials"].keys()
    if missing:
        raise ValueError(f"Missing skyline materials: {sorted(missing)}")
    actor = next(a for a in scene["buildings"] if a.get("mesh_id") == "beijing_etown_buildings")
    path = f"meshes/{_ID}.obj"
    mb.export_obj(Path(folder)/path)
    scene["custom_meshes"].append(dict(id=_ID, obj_path=path, category="building",
                                       source="generated", materials=mb.materials_used))
    scene["buildings"].append(dict(actor, id=_ID, mesh_id=_ID, source="generated",
                                   tags=["office_roofs", "backdrop"], material_overrides={}))
    for key in ("r18_meshes", "r09_import_normals", "nanite_meshes"):
        scene.setdefault(key, []).append(_ID)
