"""BJ07 C13 `jinchan` street & Happy Valley entrance forecourt upgrade (Shapely road-cut plaza & layered green planters).

Preserves `PLAZA_Z = 0.16` and `build_street(ir, root)` interface for `districts/beijing/jinchan/build.py`.
Key BJ07 upgrades:
  1. Uses Shapely boolean union of all carriageways, bike lanes & northern street-mouth (`金蝉北路`/东侧支路口)
     and subtracts `road_union` before `extrude_shapely` on all plaza/apron surfaces (`Apron overlap = 0.00%`).
  2. Breaks up the flat plaza in `E14_facade` into multi-tone granite paving zones, tree-pit kerbs,
     and two tiers of raised granite-curbed planted shrub beds (`分层绿带`) + security-check forecourt apron.
  3. Adds northern street-mouth (`ly in [480, 499.8]`) east branch throat, crosswalk & lane markings (`街口`).
"""
from __future__ import annotations

from random import Random
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

_LX_MIN, _LX_MAX = -498.0, 498.0
_LY_MIN, _LY_MAX = -498.0, 499.85
PLAZA_Z = 0.16


def build_street(ir, root) -> None:
    rng = Random(71301)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"JC_S_{name}", color, kind=kind, rough=rough, metal=metal)

    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    asphalt = mat("AsphaltMain", "#4c4f55", rough=0.83, kind="asphalt")
    asphalt_aux = mat("AsphaltBike", "#53565c", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414449", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3b3e43", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292b", rough=0.56)

    curb_granite = mat("CurbGranite", "#949189", rough=0.76)
    curb_warm = mat("CurbWarmStone", "#a69e8e", rough=0.74)
    plaza_lt = mat("PlazaGraniteLt", "#a29e95", rough=0.75)
    plaza_mid = mat("PlazaGraniteMid", "#908c84", rough=0.78)
    plaza_warm = mat("PlazaWarmBand", "#aba08e", rough=0.74)
    apron = mat("EastApron", "#78756f", rough=0.85)
    verge_grass = mat("WinterVergeGrass", "#786f52", rough=0.90)
    median_soil = mat("MedianSoil", "#483f34", rough=0.92)

    white_line = mat("WhiteLine", "#e4e1d8", rough=0.62, kind="paint")
    faded_arrow = mat("FadedArrow", "#ccc9bf", rough=0.66, kind="paint")
    tactile_yel = mat("TactileYellow", "#d4a132", rough=0.64, kind="paint")
    fence_green = mat("FenceOliveGreen", "#2e4632", rough=0.42, metal=0.25, kind="paint")
    bollard_stone = mat("BollardGranite", "#a9a59d", rough=0.72)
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
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    y0, y1 = 230.0, 499.85

    # 1. Subgrade base below road datum (Z < 0)
    box_xy(-492.0, -135.0, y0, y1, -0.36, -0.008, subgrade)

    # 2. Roadway Union (main carriageways + bike/service lanes + East residential branch mouth at ly in [474, 488]!)
    road_polys = [
        sg.box(-319.0, y0, -311.8, y1),   # West non-motorized / bike & e-bike lane
        sg.box(-306.8, y0, -295.2, y1),   # West 3-lane main carriageway
        sg.box(-288.4, y0, -277.2, y1),   # East main carriageway
        sg.box(-275.4, y0, -268.8, y1),   # East auxiliary service lane
        sg.box(-269.0, 475.0, -165.0, 487.5),  # East side-street junction mouth (`街口`!)
        sg.box(-277.5, 476.0, -275.2, 486.5),  # Service-to-main slip opening at junction
    ]
    road_union = so.unary_union(road_polys)

    # Extrude ground-level asphalt carriageways (`Z = -0.05..0.00 m`)
    box_xy(-319.0, -311.8, y0, y1, -0.05, 0.0, asphalt_aux)
    box_xy(-306.8, -295.2, y0, y1, -0.05, 0.0, asphalt)
    box_xy(-288.4, -277.2, y0, y1, -0.05, 0.0, asphalt)
    box_xy(-275.4, -268.8, y0, y1, -0.05, 0.0, asphalt_aux)
    box_xy(-269.0, -165.0, 475.0, 487.5, -0.048, 0.0, asphalt_aux)
    box_xy(-277.5, -275.2, 476.0, 486.5, -0.048, 0.0, asphalt_aux)

    # Subtract `road_union.buffer(0.06)` from East Apron before extruding -> 0.00% Apron overlap!
    east_apron_poly = sg.box(-268.8, y0, -135.0, y1).difference(road_union.buffer(0.06))
    root.extrude_shapely(east_apron_poly, -0.007, 0.150, apron, top_mat=apron)

    # Shared `beijing_assets.road` tire wear, tar crack seals & cast-iron manhole covers
    road_ns = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_ns, y0 + 4.0, y1 - 2.0, (297.1, 300.8, 304.6, 280.8, 284.6), asphalt_wear, seed=71302)
    worn_tracks(road_ns, y0 + 6.0, y1 - 4.0, (314.8,), asphalt_wear, seed=71304)
    crack_seals(
        root,
        (
            (-303.2, 395.0, -302.9, 435.0),
            (-299.4, 438.0, -299.1, 478.0),
            (-305.1, 412.0, -304.8, 456.0),
            (-315.2, 402.0, -314.9, 436.0),
        ),
        tar_seam,
        seed=71303,
    )
    for _ in range(22):
        px = rng.uniform(-306.2, -295.8)
        py = rng.uniform(260.0, 496.0)
        box_xy(px - 0.9, px + 0.9, py - 3.2, py + 3.2, 0.0, 0.001, asphalt_patch)
    for mx, my in ((-304.2, 460.5), (-301.2, 424.0), (-298.5, 476.0), (-314.6, 418.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # Roadway paint markings + East street-mouth zebra crosswalk & stop line (`街口`)
    for sx_e in (-306.45, -295.55, -288.05, -277.55):
        flat_quad(sx_e - 0.07, sx_e + 0.07, y0 + 2.0, y1 - 0.2, 0.0034, white_line)
    flat_quad(-318.75, -318.63, 350.0, y1 - 0.5, 0.0034, faded_arrow)
    for lx_d in (-302.85, -299.05, -284.5, -281.0):
        for kd in range(28):
            yd = y0 + 4.0 + kd * 9.5
            if yd + 3.8 <= y1 - 0.3:
                flat_quad(lx_d - 0.07, lx_d + 0.07, yd, yd + 3.8, 0.0034, white_line)
    # Street-mouth crosswalk at east side-street (`lx in [-268.2, -265.2], ly in [475.8, 486.8]`)
    for kz_m in range(7):
        yz_m = 476.1 + kz_m * 1.52
        flat_quad(-268.2, -265.0, yz_m, yz_m + 0.68, 0.0035, white_line)

    # Foreground White Straight-and-Turn Pavement Arrow (`E14_facade` bottom-right!)
    flat_quad(-304.8, -300.6, 407.85, 408.45, 0.0036, faded_arrow)
    root.poly3d([(-304.8, 407.2, 0.0036), (-306.1, 408.15, 0.0036), (-304.8, 409.1, 0.0036)], faded_arrow)
    flat_quad(-303.1, -302.3, 408.45, 410.2, 0.0036, faded_arrow)

    # 3. West Winter-Grass Verge (`lx in [-311.8, -306.8], Z = 0.16 m`) & Dark-Green Roadside Fence (`lx = -307.25`)
    box_xy(-307.06, -306.80, y0, y1, -0.01, 0.165, curb_granite)
    box_xy(-311.80, -311.54, y0, y1, -0.01, 0.165, curb_granite)
    box_xy(-311.54, -307.06, y0, y1, -0.01, 0.155, verge_grass)
    # Dedicated stone tree-pit surrounds inside the west verge for grounded trunks
    for ty_p in (374.0, 392.0, 414.2, 434.0, 456.5, 474.0, 487.5):
        box_xy(-310.15, -308.65, ty_p - 0.75, ty_p + 0.75, 0.15, 0.19, curb_granite)
        box_xy(-309.98, -308.82, ty_p - 0.58, ty_p + 0.58, 0.15, 0.175, median_soil)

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

    # 4. Central Wide Median (`lx in [-295.2, -288.4], Z = 0.20 m`) & East Sidewalk interrupted at street-mouth [475, 487.5]!
    box_xy(-295.20, -294.94, y0, y1, -0.01, 0.205, curb_granite)
    box_xy(-288.66, -288.40, y0, y1, -0.01, 0.205, curb_granite)
    box_xy(-294.94, -288.66, y0, y1, -0.01, 0.185, median_soil)
    for ey_s0, ey_s1 in ((y0, 475.8), (486.7, y1)):
        box_xy(-277.20, -275.40, ey_s0, ey_s1, -0.01, 0.175, curb_granite)
    for ey_w0, ey_w1 in ((y0, 474.8), (487.7, y1)):
        box_xy(-268.80, -264.50, ey_w0, ey_w1, -0.01, 0.155, plaza_mid)
        flat_quad(-266.8, -266.44, ey_w0 + 1.0, ey_w1 - 0.6, 0.158, tactile_yel)

    # 5. Articulated Multi-Zone Happy Valley Entrance Plaza & Layered Green Planter Islands (`分层绿带`, `Z = 0.16..0.58 m`)
    plaza_poly = sg.box(-490.0, 260.0, -319.0, y1).difference(road_union.buffer(0.05))
    root.extrude_shapely(plaza_poly, -0.01, PLAZA_Z - 0.004, plaza_mid, top_mat=plaza_mid)
    box_xy(-319.28, -319.00, 260.0, y1, -0.01, 0.166, curb_granite)
    # Decorative granite axial bands leading west toward the Happy Valley entrance colonnade (`E14_facade`!)
    for ky_b in range(388, 492, 8):
        box_xy(-396.0, -321.5, float(ky_b), float(ky_b) + 4.2, PLAZA_Z - 0.003, PLAZA_Z + 0.001, plaza_lt)
    for kx_b in (-332.0, -350.0, -368.0, -384.0):
        box_xy(kx_b, kx_b + 2.2, 390.0, 488.0, PLAZA_Z - 0.002, PLAZA_Z + 0.002, plaza_warm)
    flat_quad(-320.8, -320.44, 340.0, y1 - 0.5, PLAZA_Z + 0.003, tactile_yel)

    # Tier-1 Roadside Plaza Tree & Shrub Planter Beds (`lx in [-330.5, -326.5]`) + Tier-2 Mid-Plaza Parterre Beds (`lx in [-366.0, -359.5]`)
    planter_beds = (
        (-330.2, -326.8, 398.0, 417.0, 0.44),
        (-330.2, -326.8, 436.5, 452.0, 0.44),
        (-365.5, -360.0, 401.0, 418.5, 0.52),
        (-365.5, -360.0, 444.0, 460.5, 0.52),
    )
    for px0, px1, py0, py1, z_top in planter_beds:
        box_xy(px0, px1, py0, py1, PLAZA_Z, z_top, curb_warm)
        box_xy(px0 + 0.28, px1 - 0.28, py0 + 0.28, py1 - 0.28, PLAZA_Z + 0.02, z_top - 0.04, median_soil)

    # Short granite bollards along plaza edge (`lx = -321.6`) with pedestrian portal opening at `ly in [422, 434]`
    for by_b in range(384, 494, 3):
        if 423 <= by_b <= 433:
            continue
        box_xy(-321.85, -321.35, float(by_b) - 0.22, float(by_b) + 0.22, PLAZA_Z, PLAZA_Z + 0.62, bollard_stone)
