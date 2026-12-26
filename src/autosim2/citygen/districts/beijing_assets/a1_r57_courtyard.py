"""Street-level curtain wall at the far end of the station promenade.

The R36 tower footprints, seven-metre podium and leading silver fins fix the
limits. The entrance, canopy, pier spacing and blind positions are design
inferences. The gap and return between the two staggered towers stay open.
Coordinates are Rongjing metres. No changes to the original tower geometry.
"""

from dataclasses import dataclass
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import _point
from .roads_streetscape import RJ_BRG

_ID = "R57_CourtEnd"
_FRAME = "r42_ink_metal"
_DARK = "foyer_gunmetal_dark"
_EDGE = "r37_arcade_satin"
_FIN = "r22_hans_aluminium"
_STONE = "r25_kerbstone"
_OPAL = "r37_arcade_opal"
_BLUE = "r19_blue_slab"
_SHADE = "r19_blue_return"
_SKY = "r19_blue_sky"


@dataclass(frozen=True)
class _Wall:
    """Distance d is measured out from the original glass back panel."""

    mb: MeshBuilder
    line: float
    side: bool = False

    def point(self, u, d):
        return _point(self.line + d, u) if self.side else _point(u, self.line - d)

    def block(self, a, b, z, h, d, depth, mat):
        # d locates the outer face. Hidden backs extend into the old wall
        # or supporting frame, never onto its exact plane.
        self.mb.add_box(
            *self.point((a + b) * 0.5, d - 0.5 * depth),
            z,
            b - a,
            depth,
            h,
            mat,
            bearing_deg=RJ_BRG + (90.0 if self.side else 0.0),
            bottom=z > 0.16,
            uv_scale_m=2.35,
        )

    def pane(self, a, b, z, top, d, column, row, mat):
        # One complete R36 module per piece of insulated glass. Inset UVs
        # keep the roof and neighbouring modules out of the glass border.
        lo = (column % 96 + 0.046) / 96
        hi = (column % 96 + 0.954) / 96
        v = (row + 0.064) / 32
        V = (row + 0.935) / 32
        p, q = self.point(b, d), self.point(a, d)
        self.mb.add_quad(
            (*p, z), (*q, z), (*q, top), (*p, top), mat, uvs=((lo, v), (hi, v), (hi, V), (lo, V))
        )


def _screen(wall, a, b, count, offset, returning=False):
    """Two-storey perimeter glazing with a deep shadow line at the sill."""
    step = (b - a) / count
    wall.block(a, b, 0.125, 0.423, 0.241, 0.293, _STONE)
    wall.block(a + 0.008, b - 0.008, 0.54, 0.101, 0.259, 0.278, _FRAME)
    wall.block(a, b, 3.685, 0.217, 0.203, 0.224, _FRAME)
    wall.block(a + 0.009, b - 0.009, 3.776, 0.06, 0.224, 0.052, _EDGE)
    wall.block(a, b, 6.515, 0.259, 0.214, 0.248, _DARK)
    for j in range(count):
        x = a + j * step
        n = offset + j
        recess = 0.057 if returning else 0.069
        glass = _SHADE if returning or n % 7 in (1, 3) else _BLUE
        wall.pane(x, x + step, 0.617, 3.72, recess, n, 14, glass)
        wall.pane(x, x + step, 3.871, 6.57, recess, n, 15, _BLUE if returning or n % 6 < 4 else _SKY)
    for j in range(count + 1):
        x = a + j * step
        if 0 < j < count and j % 4 == 0:
            wall.block(x - 0.123, x + 0.123, 0.583, 6.061, 0.295, 0.332, _EDGE)
            wall.block(x - 0.064, x + 0.064, 0.62, 5.943, 0.315, 0.051, _FIN)
        else:
            wall.block(x - 0.045, x + 0.045, 0.602, 6.027, 0.177, 0.199, _FRAME)


def _blade(wall, x, width):
    """Pick up the silver blade at the exact R36 elevation and axis."""
    lo, hi = x - 0.5 * width, x + 0.5 * width
    wall.block(lo - 0.096, hi + 0.094, 0.124, 6.638, 0.462, 0.51, _DARK)
    wall.block(lo, hi, 0.438, 6.331, 0.506, 0.093, _FIN)
    wall.block(lo + 0.036, lo + 0.117, 0.441, 6.287, 0.527, 0.054, "metal_silver_clad")
    for h in (1.78, 3.739, 5.327):
        wall.block(lo + 0.125, hi - 0.007, h, 0.034, 0.52, 0.043, _EDGE)


def _entry(wall):
    """Shadowed automatic doors and a cantilever over the existing route."""
    a, b = 116.12, 123.78
    pitch = (b - a) / 8
    box = wall.block
    # Darker, set-back glazed doors below the two-storey light. A continuous
    # kick plate terminates the doors above the existing 160 mm paving.
    for i in range(8):
        x = a + i * pitch
        wall.pane(x, x + pitch, 0.134, 2.886, 0.027, 27 + i, 5, _SHADE if i not in (3, 4) else _BLUE)
        wall.pane(x, x + pitch, 2.946, 3.863, 0.038, 27 + i, 6, _SHADE)
        if i in (1, 2, 5, 6):
            box(x + 0.054, x + pitch - 0.054, 1.267, 0.058, 0.069, 0.054, _EDGE)
    box(a, b, 0.186, 0.119, 0.057, 0.043, _DARK)
    box(a, b, 2.841, 0.172, 0.116, 0.145, _EDGE)
    for j in range(9):
        x = a + j * pitch
        box(x - 0.034, x + 0.034, 0.135, 3.678, 0.078, 0.106, _FRAME if j % 2 == 0 else _EDGE)
    for j in range(4):
        x = a + 2 * j * pitch
        wall.pane(x, x + 2 * pitch, 4.072, 6.612, 0.061, 48 + j, 22, _BLUE if j < 2 else _SKY)
        box(x - 0.053, x + 0.053, 4.013, 2.604, 0.172, 0.192, _FRAME)
    box(a, b, 6.54, 0.227, 0.223, 0.255, _DARK)
    box(a, b, 5.853, 0.099, 0.165, 0.187, _FRAME)
    for x in (a - 0.273, b + 0.273):
        box(x - 0.296, x + 0.296, 0.118, 6.655, 0.65, 0.714, _EDGE)
        box(x - 0.234, x + 0.234, 0.46, 6.287, 0.691, 0.083, _FIN)
        box(x - 0.308, x + 0.308, 0.123, 0.364, 0.707, 0.749, _STONE)
    # A dark underside, folded front edge and inset opal strips. No lights
    # or translucent materials, so the glass detail survives at 200 metres.
    box(a - 1.114, b + 1.114, 3.664, 0.493, 3.024, 3.077, _DARK)
    box(a - 1.142, b + 1.142, 3.798, 0.291, 3.083, 0.095, _FIN)
    box(a - 1.132, b + 1.132, 4.067, 0.105, 3.132, 0.167, _EDGE)
    for j in range(5):
        x = a - 0.884 + 2.31 * j
        box(x - 0.04, x + 0.04, 3.594, 0.106, 2.943, 2.982, _FRAME)
    for x in (a + 0.45, a + 3.009, a + 5.568):
        box(x, x + 1.664, 3.633, 0.058, 2.319, 0.166, _OPAL)
    for x in (a + 0.36, a + 4.192):
        box(x, x + 3.12, 2.904, 0.046, 0.142, 0.044, _OPAL)


def _podium(mb):
    # Main approach. The front side of the old body lies on r=224,
    # s=111.61..129.89. Its silver return above is centred at s=126.47.
    lobby = _Wall(mb, 224.0)
    _screen(lobby, 111.632, 115.762, 3, 5)
    _screen(lobby, 124.138, 129.865, 4, 24)
    _entry(lobby)
    _blade(lobby, 126.47, 1.31)
    # Continue just the top ventilation band below the existing R36
    # mechanical strip on the narrower wing. The door remains clear below.
    lobby.block(113.722, 117.158, 4.676, 1.875, 0.744, 0.806, _DARK)
    for j in range(7):
        lobby.block(113.767, 117.108, 4.763 + 0.262 * j, 0.084, 0.902, 0.194, _EDGE)
    for x in (113.788, 115.439, 117.082):
        lobby.block(x - 0.042, x + 0.042, 4.69, 1.854, 0.918, 0.294, _FRAME)
    # The right-hand wing is 17 m closer. Continue the glazing around its
    # corner and into the return instead of closing this gap with a bridge.
    main = _Wall(mb, 207.0)
    _screen(main, 87.135, 111.365, 16, 36)
    _blade(main, 107.24, 1.77)
    side = _Wall(mb, 111.39, True)
    _screen(side, 207.126, 223.606, 11, 62, True)
    main.block(110.974, 111.676, 0.129, 6.646, 0.395, 0.829, _EDGE)
    main.block(111.251, 111.619, 0.44, 6.302, 0.416, 0.104, _FIN)
    # The horizontal louvres of the upper mechanical strip carry down to
    # the base at the same centreline, behind the planted promenade.
    main.block(89.976, 94.414, 0.526, 6.179, 0.326, 0.38, _DARK)
    for j in range(17):
        main.block(90.046, 94.336, 0.686 + j * 0.342, 0.106, 0.513, 0.226, _EDGE)
    for x in (90.007, 94.38):
        main.block(x - 0.065, x + 0.065, 0.506, 6.24, 0.541, 0.263, _FRAME)


def finish_courtyard(scene, folder):
    if scene.get("r57_courtyard") or not scene.get("r36_crown") or not scene.get("r55_backlane"):
        return
    template = next(a for a in scene["buildings"] if a["id"] == "R19_A1Crown")
    mb = MeshBuilder(_ID)
    _podium(mb)
    if not set(mb.materials_used) <= scene["materials"].keys():
        raise ValueError("Missing tower base palette")
    path = f"meshes/{_ID}.obj"
    mb.export_obj(Path(folder) / path)
    scene["custom_meshes"].append(
        dict(id=_ID, obj_path=path, materials=mb.materials_used, category="building", source="generated")
    )
    scene["buildings"].append(
        dict(template, id=_ID, mesh_id=_ID, tags=[_ID, "backdrop"], material=_FRAME)
    )
    for k in ("r57_meshes", "r09_import_normals", "nanite_meshes"):
        scene.setdefault(k, []).append(_ID)
    scene["r57_courtyard"] = dict(wings=2, triangles=mb.triangle_count, estimated=True)
    cam = next(c for c in scene["cameras"] if c["id"] == "BackLane")
    scene["cameras"].append(
        dict(
            cam,
            id="CourtEnd",
            position_en_m=[*_point(129.34, 189.72), 0.0],
            height_above_surface_m=1.79,
            bearing_deg=181.4,
            pitch_deg=3.4,
            hfov_deg=77.2,
            description="Staggered office podiums at the end of the station promenade",
        )
    )
