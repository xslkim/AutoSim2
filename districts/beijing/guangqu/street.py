"""Two separate road networks (~500 m apart) for BJ06 C12 `guangqu` (`[3000, -3000, 4000, -2000]`).

Frame: `origin = (3500.0, -2500.0, 0.0), rotation_deg = 0.0` (`core`: `lx, ly in [-500, +500]`).
  - Sub-Site A (`E13_axis` around `(22.0, -479.0)`):
    Guangqu Expressway under-bridge & auxiliary corridor (`lx in [-250, +135], ly in [-499.85, -415.0]`),
    intersected by Guanghua Ave (`广化大街`, `w373962310` at `lx = -7.6` & `w373962322` at `lx = +4.6`).
    Strictly clipped at South grid line `ly = -499.85` (`wy = -2999.85 >= -3000.0`), with cross-boundary
    south pavement/viaduct continuation placed in `context.py` and reported in `ports.json`.
  - Sub-Site B (`E13_facade` around `(97.3, +15.1)`):
    Baiziwan South 1st Rd (`百子湾南一路`, `lx in [-60, +335], ly in [-65, +115]`) with central white arch
    guardrail, curb parking stalls, zebra crosswalk & raised `Z = 0.75 m` Yanhai Silo City retail terrace.
"""
from __future__ import annotations

from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

LOFT_TERRACE_Z = 0.75


def _build_site_a_underbridge_street(root, mats) -> None:
    """Sub-Site A (`E13_axis`): Guangqu under-bridge corridor (`ly in [-499.85, -415.0]`, clipped cleanly at `Y = -3000`)."""
    rng = Random(61201)
    x0, x1 = -250.0, 135.0
    y_south = -499.85  # Strict South tile boundary Y = -3000.0 + 0.15 m margin

    def box_a(xa: float, xb: float, ya: float, yb: float, z0: float, z1: float, m: int) -> None:
        x_lo, x_hi = max(x0, min(xa, xb)), min(x1, max(xa, xb))
        y_lo, y_hi = max(y_south, min(ya, yb)), min(-415.0, max(ya, yb))
        if x_hi - x_lo < 1e-4 or y_hi - y_lo < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box((0.5 * (x_lo + x_hi), 0.5 * (y_lo + y_hi), 0.5 * (z0 + z1)), (x_hi - x_lo, y_hi - y_lo, abs(z1 - z0)), m)

    def quad_a(xa: float, xb: float, ya: float, yb: float, z: float, m: int) -> None:
        x_lo, x_hi = max(x0, min(xa, xb)), min(x1, max(xa, xb))
        y_lo, y_hi = max(y_south, min(ya, yb)), min(-415.0, max(ya, yb))
        if x_hi - x_lo < 1e-4 or y_hi - y_lo < 1e-4:
            return
        root.quad((x_lo, y_lo, z), (x_hi, y_lo, z), (x_hi, y_hi, z), (x_lo, y_hi, z), m)

    # 1. Subgrade & flanking urban lot aprons
    box_a(x0, x1, y_south, -415.0, -0.35, -0.008, mats["subgrade"])
    box_a(x0, x1, -444.0, -415.0, -0.007, 0.145, mats["apron"])

    # 2. Guangqu Under-Bridge & Auxiliary Carriageways (`Z = 0.00 m`, angling gently `-0.065` WSW to match `264.2 deg`!)
    # Main under-bridge carriageways (`ly in [-484.2, -452.0]`):
    #   - Camera carriageway (`ly in [-483.8, -472.2]`): 3 lanes around `ly = -479.0` (`E13_axis` eye!)
    #   - Under-viaduct central pier island (`ly in [-472.2, -468.2], Z = 0.18 m`, seen on right of `E13_axis`!)
    #   - North westbound under-bridge carriageway (`ly in [-468.2, -454.0]`, cars visible under dark girder on far right!)
    box_a(x0, x1, -491.5, -452.0, -0.05, 0.0, mats["asphalt_main"])
    # Guanghua Ave (`广化大街`, `w373962310` at `lx = -7.6` & `w373962322` at `lx = +4.6`) N-S crossroad (`lx in [-15.5, +11.5]`)!
    box_a(-15.5, 11.5, y_south, -415.0, -0.048, 0.0, mats["asphalt_main"])

    # Red oxide non-motorized / bike lane on left (`South`, `ly in [-488.8, -484.6]`, clearly visible ahead-left in `E13_axis`!)
    for seg_x0, seg_x1 in ((x0, -16.0), (12.0, x1)):
        box_a(seg_x0, seg_x1, -484.6, -483.8, -0.01, 0.155, mats["curb_granite"])
        box_a(seg_x0, seg_x1, -488.8, -484.6, -0.02, 0.015, mats["red_bike_asphalt"])
        # South outer pedestrian sidewalk (`ly in [-499.85, -488.8], Z = 0.15 m`)
        box_a(seg_x0, seg_x1, -489.08, -488.80, -0.01, 0.158, mats["curb_granite"])
        box_a(seg_x0, seg_x1, y_south, -489.08, -0.01, 0.150, mats["paver_grey"])
        quad_a(seg_x0 + 1.0, seg_x1 - 1.0, -491.8, -491.44, 0.153, mats["tactile_yel"])

    # Raised concrete viaduct-pier median island on right of camera (`ly in [-472.2, -468.2], Z = 0.18 m`, `E13_axis` right!)
    for seg_x0, seg_x1 in ((x0, -20.0), (14.5, x1)):
        box_a(seg_x0, seg_x1, -472.2, -471.92, -0.01, 0.185, mats["curb_granite"])
        box_a(seg_x0, seg_x1, -468.48, -468.20, -0.01, 0.185, mats["curb_granite"])
        box_a(seg_x0, seg_x1, -471.92, -468.48, -0.01, 0.180, mats["paver_dk"])
        # North outer sidewalk (`ly in [-454.0, -444.0], Z = 0.15 m`)
        box_a(seg_x0, seg_x1, -454.0, -453.74, -0.01, 0.156, mats["curb_granite"])
        box_a(seg_x0, seg_x1, -453.74, -444.0, -0.01, 0.150, mats["paver_grey"])

    # Shared `beijing_assets.road` worn tire tracks, crack seals & manhole cover (visible right-foreground of `E13_axis`!)
    worn_tracks(root, x0 + 4.0, x1 - 4.0, (-481.6, -478.2, -474.8, -464.5, -460.5), mats["asphalt_wear"], seed=61202)
    crack_seals(
        root,
        ((8.0, -480.5, 36.0, -480.1), (-8.0, -477.2, 26.0, -477.6), (14.0, -475.0, 42.0, -474.8)),
        mats["tar_seam"],
        seed=61203,
    )
    for _ in range(20):
        px = rng.uniform(-190.0, 115.0)
        py = rng.uniform(-483.2, -455.0)
        box_a(px - 2.4, px + 2.4, py - 0.8, py + 0.8, 0.0, 0.001, mats["asphalt_patch"])
    for mx, my in ((17.2, -477.1), (4.5, -480.8), (-22.0, -478.5)):
        iron_cover(root, mx, my, mats["cast_iron"], mats["drain_pit"])

    # Lane markings, stop lines & red-and-white intersection crosswalks (`E13_axis` ahead!)
    for ly_d in (-480.4, -476.4, -463.5, -459.0):
        for kd in range(38):
            xd = x0 + 4.0 + kd * 9.8
            if (xd + 3.8 <= -21.0) or (xd >= 16.0 and xd + 3.8 <= x1 - 2.0):
                quad_a(xd, xd + 3.8, ly_d - 0.07, ly_d + 0.07, 0.0034, mats["faded_line"])
    # Zebra crosswalks across Guanghua Ave mouth (`lx in [-19.5, -16.0]` & `[+12.0, +15.5]`)
    for cx_z in (-19.2, 12.2):
        for kz in range(8):
            yz = -483.2 + kz * 1.35
            quad_a(cx_z, cx_z + 3.0, yz, yz + 0.62, 0.0035, mats["white_line"])


def _build_site_b_baiziwan_street(root, mats) -> None:
    """Sub-Site B (`E13_facade` around `(97.3, +15.1)`): Baiziwan South 1st Rd (`百子湾南一路`) & Loft retail terrace."""
    rng = Random(61221)
    x0, x1 = -55.0, 330.0
    xm, xspan = 0.5 * (x0 + x1), x1 - x0
    yc = 16.5  # Road median axis (`Ref_E13_facade` at `ly = 15.1` is 1.4 m south of median, in eastbound lane!)

    # 1. Subgrade & north/south urban block aprons (`ly in [-68.0, +115.0]`)
    root.box((xm, 23.5, -0.22), (xspan, 183.0, 0.42), mats["subgrade"])
    root.box((xm, -34.0, 0.065), (xspan, 68.0, 0.14), mats["apron"])
    root.box((xm, 72.0, 0.065), (xspan, 86.0, 0.14), mats["apron"])

    # 2. Baiziwan South 1st Rd Carriageway (`ly in [8.8, 25.4], Z = 0.00 m`) + N-S branch (`w1562453207` at `lx = 90.0`)
    root.box((xm, 17.1, -0.04), (xspan, 16.6, 0.08), mats["asphalt_service"])
    root.box((90.0, 70.0, -0.038), (11.0, 90.0, 0.08), mats["asphalt_service"])
    worn_tracks(root, x0 + 4.0, x1 - 4.0, (14.4, 19.2), mats["asphalt_wear"], seed=61222)
    crack_seals(
        root,
        ((82.0, 14.2, 118.0, 14.5), (94.0, 11.8, 134.0, 11.5), (70.0, 19.8, 112.0, 20.1)),
        mats["tar_seam"],
        seed=61223,
    )
    for _ in range(16):
        px = rng.uniform(-35.0, 310.0)
        py = rng.uniform(9.5, 24.5)
        root.box((px, py, 0.0005), (rng.uniform(2.0, 6.5), rng.uniform(0.8, 1.8), 0.001), mats["asphalt_patch"])
    # Manhole cover right in foreground of `E13_facade` (`(100.6, 15.6)`)!
    for mx, my in ((100.6, 15.6), (118.0, 13.4), (142.0, 18.8)):
        iron_cover(root, mx, my, mats["cast_iron"], mats["drain_pit"])

    # Roadway paint markings: double amber median stripes at `ly = 16.40, 16.62`, solid white parking/bike lines, faded crosswalk!
    for y_amb in (16.38, 16.62):
        root.quad((x0 + 2.0, y_amb - 0.06, 0.0035), (x1 - 2.0, y_amb - 0.06, 0.0035),
                  (x1 - 2.0, y_amb + 0.06, 0.0035), (x0 + 2.0, y_amb + 0.06, 0.0035), mats["amber_line"])
    for y_sol in (12.65, 21.35):
        root.quad((x0 + 2.0, y_sol - 0.065, 0.0034), (x1 - 2.0, y_sol - 0.065, 0.0034),
                  (x1 - 2.0, y_sol + 0.065, 0.0034), (x0 + 2.0, y_sol + 0.065, 0.0034), mats["white_line"])
    # Faded zebra crosswalk right under/ahead of `Ref_E13_facade` (`lx in [99.2, 102.6]`, visible at bottom of `E13_facade`!)
    for kz in range(11):
        yz = 9.6 + kz * 1.42
        if yz + 0.62 <= 24.6:
            root.quad((99.2, yz, 0.0034), (102.6, yz, 0.0034), (102.6, yz + 0.62, 0.0034), (99.2, yz + 0.62, 0.0034), mats["faded_line"])

    # 3. White Rounded-Top Beijing Median Guardrail (`ly = 16.50`, prominent on left of `E13_facade`!)
    bay = 3.0
    n_bays = int((x1 - x0 - 6.0) // bay)
    for bi in range(n_bays):
        xb0 = x0 + 3.0 + bi * bay
        if 85.0 <= xb0 <= 95.0:
            continue  # Pedestrian/branch opening
        root.box((xb0, yc, 0.04), (0.34, 0.44, 0.08), mats["paver_dk"])
        root.box((xb0, yc, 0.56), (0.07, 0.07, 0.98), mats["fence_white"])
        root.box((xb0 + 0.5 * bay, yc, 0.96), (bay - 0.06, 0.05, 0.05), mats["fence_white"])
        root.box((xb0 + 0.5 * bay, yc, 0.22), (bay - 0.06, 0.05, 0.05), mats["fence_white"])
        n_pk = 8 if (82.0 <= xb0 <= 165.0) else 3
        for pk in range(n_pk):
            xp_k = xb0 + 0.18 + (pk + 0.5) * ((bay - 0.36) / n_pk)
            root.box((xp_k, yc, 0.59), (0.028, 0.036, 0.74), mats["fence_white"])

    # 4. North & South Sidewalks (`Z = 0.15 m`) + Red-Brick Steps & Raised Yanhai Silo City Retail Terrace (`Z = 0.75 m`)!
    # North sidewalk (`ly in [25.4, 29.8]`)
    root.box((xm, 25.53, 0.075), (xspan, 0.26, 0.16), mats["curb_granite"])
    root.box((xm, 27.70, 0.072), (xspan, 4.10, 0.15), mats["paver_grey"])
    # South lower sidewalk (`ly in [5.2, 8.8], Z = 0.15 m`) with black wrought-iron planter railing in foreground (`lx in [103.5, 113.5]`)
    root.box((xm, 8.67, 0.075), (xspan, 0.26, 0.16), mats["curb_granite"])
    root.box((xm, 7.00, 0.072), (xspan, 3.10, 0.15), mats["paver_grey"])
    for rx_f in (103.8, 108.6, 113.4):
        root.box((rx_f, 8.35, 0.55), (0.06, 0.06, 0.80), mats["cast_iron"])
    root.box((108.6, 8.35, 0.88), (9.6, 0.05, 0.05), mats["cast_iron"])
    root.box((105.8, 8.35, 0.55), (0.05, 3.10, 0.78), mats["cast_iron"])

    # Reddish-terracotta brick terrace steps (`ly in [3.8, 5.4], lx in [103.0, 215.0], Z = 0.15 -> 0.75 m`, `E13_facade` right!)
    for si in range(4):
        sy1 = 5.45 - si * 0.40
        sz1 = 0.15 + (si + 1) * ((LOFT_TERRACE_Z - 0.15) / 4.0)
        root.box((159.0, 0.5 * (3.6 + sy1), 0.5 * (0.14 + sz1)), (112.0, sy1 - 3.6, sz1 - 0.14), mats["step_brick"])

    # Raised Yanhai Silo City Retail Promenade (`ly in [-6.5, +3.8], lx in [95.0, 225.0], Z = 0.75 m`)
    root.box((160.0, -1.35, 0.375), (130.0, 10.3, LOFT_TERRACE_Z), mats["paver_grey"])


def build_street(ir, root) -> None:
    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"GQ_S_{name}", color, kind=kind, rough=rough, metal=metal)

    mats = {
        "subgrade": mat("Subgrade", "#42403c", rough=0.92),
        "apphalt": mat("Asphalt", "#4d5056", rough=0.83, kind="asphalt"),
        "asphalt_main": mat("AsphaltMain", "#4d5056", rough=0.83, kind="asphalt"),
        "asphalt_service": mat("AsphaltService", "#52555b", rough=0.82, kind="asphalt"),
        "asphalt_patch": mat("AsphaltPatch", "#42454a", rough=0.79, kind="asphalt"),
        "asphalt_wear": mat("AsphaltWear", "#3b3e43", rough=0.72, kind="asphalt"),
        "red_bike_asphalt": mat("RedBikeLane", "#8b463d", rough=0.80, kind="asphalt"),
        "tar_seam": mat("TarSeam", "#28292b", rough=0.56),
        "apron": mat("LotApron", "#78756f", rough=0.85),
        "curb_granite": mat("CurbGranite", "#918e86", rough=0.76),
        "paver_grey": mat("PaverGrey", "#949089", rough=0.77),
        "paver_dk": mat("PaverDark", "#74716b", rough=0.80),
        "step_brick": mat("StepRedBrick", "#78423a", rough=0.78),
        "white_line": mat("WhiteLine", "#e3e0d7", rough=0.62, kind="paint"),
        "faded_line": mat("FadedArrow", "#c3c0b7", rough=0.68, kind="paint"),
        "amber_line": mat("AmberLine", "#d98d30", rough=0.60, kind="paint"),
        "tactile_yel": mat("TactileYellow", "#d4a132", rough=0.64, kind="paint"),
        "fence_white": mat("MedianFenceWhite", "#e7e9eb", rough=0.34, metal=0.18, kind="paint"),
        "cast_iron": mat("CastIron", "#343537", rough=0.55, metal=0.52, kind="metal"),
        "drain_pit": mat("DrainPit", "#1e1f21", rough=0.90),
    }
    _build_site_a_underbridge_street(root, mats)
    _build_site_b_baiziwan_street(root, mats)
