"""Jinchan West Rd (`金蝉西路`) dual-carriageway boulevard, green railing & Happy Valley Entrance Plaza (`jinchan`).

Frame: `origin = (3500.0, -5500.0, 0.0), rotation_deg = 0.0` (`core`: `lx, ly in [-500, +500]`).
  - `Ref_E14_axis`: `(-299.9, +452.3)` looking NNW (`343.33 deg`), `47.7 m` south of North boundary `ly = +500.0`.
  - `Ref_E14_facade`: `(-300.0, +410.7)` looking WNW (`283.83 deg`), `41.6 m` south of `Ref_E14_axis`.

Cross-section along OSM ways (`w1058131092` west bike/service lane, `w1058131090` west carriageway,
`w173183461` east carriageway, `w173183460` east service lane):
  - West Happy Valley Entrance Plaza (`lx in [-472.0, -319.0], ly in [+260.0, +499.8], Z = 0.16 m`)
  - West Non-Motorized / Bike Lane (`lx in [-319.0, -311.8], Z = 0.00 m`)
  - West Grass/Tree Verge & Dark-Green Steel Fence (`lx in [-311.8, -306.8], Z = 0.16 m`, fence at `lx = -307.25`)
  - West Main Carriageway (`lx in [-306.8, -295.2], Z = 0.00 m` — 3 lanes with white dashed dividers & directional arrows)
  - Wide Central Shrub Median (`lx in [-295.2, -288.4], Z = 0.20 m`)
  - East Main Carriageway (`lx in [-288.4, -277.2], Z = 0.00 m`) + East Divider & Service Lane (`lx in [-275.4, -268.8]`)
"""
from __future__ import annotations

from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

_LX_MIN, _LX_MAX = -498.0, 498.0
_LY_MIN, _LY_MAX = -498.0, 499.85  # Strict North grid boundary Y = -5000.0
PLAZA_Z = 0.16


def build_street(ir, root) -> None:
    rng = Random(61301)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"JC_S_{name}", color, kind=kind, rough=rough, metal=metal)

    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    asphalt = mat("AsphaltMain", "#4d5056", rough=0.83, kind="asphalt")
    asphalt_aux = mat("AsphaltBike", "#53565c", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#42454a", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3f44", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292b", rough=0.56)

    curb_granite = mat("CurbGranite", "#928f87", rough=0.76)
    plaza_lt = mat("PlazaGraniteLt", "#9f9b93", rough=0.76)
    plaza_dk = mat("PlazaGraniteDk", "#8b877f", rough=0.79)
    apron = mat("EastApron", "#77746e", rough=0.85)
    verge_grass = mat("WinterVergeGrass", "#7c7253", rough=0.90)
    median_soil = mat("MedianSoil", "#4a4136", rough=0.92)

    white_line = mat("WhiteLine", "#e3e0d7", rough=0.62, kind="paint")
    faded_arrow = mat("FadedArrow", "#cbc8be", rough=0.66, kind="paint")
    tactile_yel = mat("TactileYellow", "#d4a132", rough=0.64, kind="paint")
    fence_green = mat("FenceOliveGreen", "#2f4733", rough=0.42, metal=0.25, kind="paint")
    bollard_stone = mat("BollardGranite", "#a8a49c", rough=0.72)
    cast_iron = mat("CastIron", "#45423f", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f21", rough=0.90)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa, xb = max(_LX_MIN, min(x0, x1)), min(_LX_MAX, max(x0, x1))
        ya, yb = max(_LY_MIN, min(y0, y1)), min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def flat_quad(x0: float, x1: float, y0: float, y1: float, z: float, m: int) -> None:
        xa, xb = max(_LX_MIN, min(x0, x1)), min(_LX_MAX, max(x0, x1))
        ya, yb = max(_LY_MIN, min(y0, y1)), min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, xb if False else ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    y0, y1 = 230.0, 499.85

    # 1. Subgrade & East Commercial/Residential Apron (`lx in [-485, -135], ly in [230, 499.85]`)
    box_xy(-485.0, -135.0, y0, y1, -0.35, -0.008, subgrade)
    box_xy(-268.8, -135.0, y0, y1, -0.007, 0.150, apron)

    # 2. Jinchan West Rd Carriageways & West Bike Lane (`Z = 0.00 m`)
    box_xy(-319.0, -311.8, y0, y1, -0.05, 0.0, asphalt_aux)   # West non-motorized / bike lane
    box_xy(-306.8, -295.2, y0, y1, -0.05, 0.0, asphalt)       # West main 3-lane carriageway
    box_xy(-288.4, -277.2, y0, y1, -0.05, 0.0, asphalt)       # East main carriageway
    box_xy(-275.4, -268.8, y0, y1, -0.05, 0.0, asphalt_aux)   # East auxiliary service lane

    # Shared `beijing_assets.road` worn tire tracks (rotated +90 deg so tracks run N-S along +Y!), crack seals & manholes
    road_ns = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_ns, y0 + 4.0, y1 - 2.0, (297.1, 300.8, 304.6, 280.8, 284.6), asphalt_wear, seed=61302)
    crack_seals(
        root,
        (
            (-303.2, 395.0, -302.9, 435.0),
            (-299.4, 438.0, -299.1, 478.0),
            (-305.1, 412.0, -304.8, 456.0),
        ),
        tar_seam,
        seed=61303,
    )
    for _ in range(20):
        px = rng.uniform(-306.2, -295.8)
        py = rng.uniform(260.0, 496.0)
        box_xy(px - 0.9, px + 0.9, py - 3.2, py + 3.2, 0.0, 0.001, asphalt_patch)
    # Cast-iron manhole cover visible left-center of `E14_axis` (`(-304.2, 460.5)`)!
    for mx, my in ((-304.2, 460.5), (-301.2, 424.0), (-298.5, 476.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # Roadway paint markings: solid white curb lines + 2 dashed white lane dividers (`E14_axis`!)
    for sx_e in (-306.45, -295.55, -288.05, -277.55):
        flat_quad(sx_e - 0.07, sx_e + 0.07, y0 + 2.0, y1 - 0.2, 0.0034, white_line)
    for lx_d in (-302.85, -299.05, -284.5, -281.0):
        for kd in range(28):
            yd = y0 + 4.0 + kd * 9.5
            if yd + 3.8 <= y1 - 0.3:
                flat_quad(lx_d - 0.07, lx_d + 0.07, yd, yd + 3.8, 0.0034, white_line)

    # Large White Straight-and-Turn Pavement Arrow right at `(-302.4, 408.2)` (`E14_facade` bottom-right foreground!)
    flat_quad(-304.8, -300.6, 407.85, 408.45, 0.0036, faded_arrow)
    root.poly3d([(-304.8, 407.2, 0.0036), (-306.1, 408.15, 0.0036), (-304.8, 409.1, 0.0036)], faded_arrow)
    flat_quad(-303.1, -302.3, 408.45, 410.2, 0.0036, faded_arrow)

    # 3. West Winter-Grass Verge (`lx in [-311.8, -306.8], Z = 0.16 m`) & Dark-Green Roadside Fence (`lx = -307.25`)
    box_xy(-307.06, -306.80, y0, y1, -0.01, 0.165, curb_granite)
    box_xy(-311.80, -311.54, y0, y1, -0.01, 0.165, curb_granite)
    box_xy(-311.54, -307.06, y0, y1, -0.01, 0.155, verge_grass)

    # Continuous Dark-Green Steel Post-and-Picket Fence (`E14_axis` left & `E14_facade` foreground!)
    bay = 2.8
    n_bays = int((y1 - 340.0) // bay)
    for bi in range(n_bays):
        yb0 = 340.0 + bi * bay
        yb1 = min(y1 - 0.1, yb0 + bay)
        box_xy(-307.30, -307.20, yb0 - 0.04, yb0 + 0.04, 0.15, 1.18, fence_green)
        box_xy(-307.28, -307.22, yb0, yb1, 1.10, 1.15, fence_green)
        box_xy(-307.28, -307.22, yb0, yb1, 0.92, 0.96, fence_green)
        box_xy(-307.28, -307.22, yb0, yb1, 0.28, 0.32, fence_green)
        n_pk = 10 if (395.0 <= yb0 <= 488.0) else 4
        for pk in range(1, n_pk):
            yp_k = yb0 + pk * ((yb1 - yb0) / n_pk)
            box_xy(-307.27, -307.23, yp_k - 0.012, yp_k + 0.012, 0.30, 1.11, fence_green)

    # 4. Central Wide Median (`lx in [-295.2, -288.4], Z = 0.20 m`) & East Divider (`lx in [-277.2, -275.4]`)
    box_xy(-295.20, -294.94, y0, y1, -0.01, 0.205, curb_granite)
    box_xy(-288.66, -288.40, y0, y1, -0.01, 0.205, curb_granite)
    box_xy(-294.94, -288.66, y0, y1, -0.01, 0.185, median_soil)
    box_xy(-277.20, -275.40, y0, y1, -0.01, 0.175, curb_granite)
    box_xy(-268.80, -264.50, y0, y1, -0.01, 0.155, plaza_dk)
    flat_quad(-266.8, -266.44, y0 + 2.0, y1 - 0.5, 0.158, tactile_yel)

    # 5. Broad Granite Happy Valley Entrance Plaza (`lx in [-482.0, -319.0], ly in [260.0, 499.85], Z = 0.16 m`)
    box_xy(-319.26, -319.00, y0, y1, -0.01, 0.165, curb_granite)
    for ci in range(16):
        cy0 = 260.0 + ci * 15.0
        cy1 = min(y1, cy0 + 14.92)
        box_xy(-482.0, -319.26, cy0, cy1, -0.01, PLAZA_Z, plaza_lt if ci % 2 == 0 else plaza_dk)
    flat_quad(-320.8, -320.44, 340.0, y1 - 0.5, PLAZA_Z + 0.003, tactile_yel)

    # Short square granite plaza bollards separating bike lane from entrance plaza (`lx = -321.8`, `E14_facade` midground!)
    for by_b in range(385, 494, 4):
        box_xy(-322.05, -321.55, float(by_b) - 0.25, float(by_b) + 0.25, PLAZA_Z, PLAZA_Z + 0.62, bollard_stone)
