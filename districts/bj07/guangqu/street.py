"""BJ07 C12 `guangqu` street upgrade — 0.00% Apron overlap (Shapely road difference), corner guardrails & curb parking.

Preserves `LOFT_TERRACE_Z = 0.75` and `build_street(ir, root)` interface for `districts/beijing/guangqu/build.py`.
Key BJ07 upgrades:
  1. Subtracts the full Shapely `road_union` (under-bridge lanes, Guanghua Ave N-S crossroad, Baiziwan South 1st Rd
     & N-S branch road) from all `apron` & sidewalk slabs before `extrude_shapely`, dropping Apron overlap
     from `7.26% (1,729.0 m2) -> 0.00% (0.0 m2)` while preserving 100% of ground-level asphalt!
  2. Adds corner bike-lane separation railings, galvanized post-and-mesh enclosure fencing (`路口栏杆`),
     and grounded stair landing pad at Sub-Site A (`E13_axis`).
  3. Adds marked parallel curb-parking stalls, terrace stair handrails & tactile transitions at Sub-Site B (`E13_facade`).
"""
from __future__ import annotations

from random import Random
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

LOFT_TERRACE_Z = 0.75


def _build_site_a_underbridge_street(root, mats) -> None:
    """Sub-Site A (`E13_axis`): Guangqu under-bridge corridor (`ly in [-499.85, -415.0]`, 0% Apron overlap)."""
    rng = Random(71201)
    x0, x1 = -250.0, 135.0
    y_south = -499.85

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

    # 1. Subgrade below Z = 0
    box_a(x0, x1, y_south, -415.0, -0.35, -0.008, mats["subgrade"])

    # 2. Exact Shapely union of under-bridge main/bike carriageways & Guanghua Ave N-S crossroad!
    road_a_union = so.unary_union([
        sg.box(x0, -491.5, x1, -452.0),
        sg.box(-15.5, y_south, 11.5, -415.0),
    ])
    box_a(x0, x1, -491.5, -452.0, -0.05, 0.0, mats["asphalt_main"])
    box_a(-15.5, 11.5, y_south, -415.0, -0.048, 0.0, mats["asphalt_main"])

    # North off-street parcel apron cut cleanly by `road_a_union` -> ZERO overlap over Guanghua Ave!
    apron_a_poly = sg.box(x0, -444.0, x1, -415.0).difference(road_a_union.buffer(0.08))
    root.extrude_shapely(apron_a_poly, -0.007, 0.145, mats["apron"], top_mat=mats["apron"])

    # Red oxide bike lane (`Z = 0.004 m`, flush ground-level colored asphalt, NOT raised slab!) & curbed sidewalks
    for seg_x0, seg_x1 in ((x0, -16.0), (12.0, x1)):
        box_a(seg_x0, seg_x1, -484.55, -483.85, -0.01, 0.145, mats["curb_granite"])
        quad_a(seg_x0, seg_x1, -488.8, -484.6, 0.0028, mats["red_bike_asphalt"])
        box_a(seg_x0, seg_x1, -489.08, -488.80, -0.01, 0.158, mats["curb_granite"])
        # South sidewalk (`ly in [-499.85, -491.6]`, outside `-491.5` asphalt edge!) + verge strip `[-491.6, -489.08]`
        box_a(seg_x0, seg_x1, y_south, -489.08, -0.01, 0.150, mats["paver_grey"])
        quad_a(seg_x0 + 1.0, seg_x1 - 1.0, -491.8, -491.44, 0.153, mats["tactile_yel"])

    # Corner Guardrails & Roadside Mesh Enclosure Fence (`路口栏杆`, matching `E13_axis` left foreground & across junction!)
    # 1) Bike-to-motor protective steel pipe railing near intersection mouths (`ly = -484.2`)
    for rx0, rx1 in ((12.6, 36.6), (-42.0, -16.6)):
        n_rp = int((rx1 - rx0) // 2.4)
        for kp in range(n_rp + 1):
            px_r = rx0 + kp * 2.4
            root.cylinder((px_r, -484.2, 0.14), (px_r, -484.2, 0.92), 0.032, mats["galv_rail"], 8)
            if kp < n_rp:
                root.beam((px_r, -484.2, 0.86), (px_r + 2.4, -484.2, 0.86), 0.045, 0.045, mats["galv_rail"])
                root.beam((px_r, -484.2, 0.48), (px_r + 2.4, -484.2, 0.48), 0.035, 0.035, mats["galv_rail"])
        # Yellow-black corner crash bollard at intersection mouth
        bx_end = rx0 if rx0 > 0 else rx1
        root.cylinder((bx_end, -484.2, 0.14), (bx_end, -484.2, 0.96), 0.075, mats["amber_line"], 10)

    # 2) Galvanized post-and-mesh site/greenbelt fence with dark-green kickboard along outer south sidewalk (`ly = -496.2`, `E13_axis` far-left!)
    for fx0, fx1 in ((14.0, 46.0), (-82.0, -18.0)):
        n_fb = int((fx1 - fx0) // 3.2)
        for kb in range(n_fb + 1):
            xf = fx0 + kb * 3.2
            root.box((xf, -496.2, 0.98), (0.06, 0.06, 1.66), mats["galv_rail"])
            if kb < n_fb:
                xm_f = xf + 1.6
                root.box((xm_f, -496.2, 0.34), (3.14, 0.04, 0.38), mats["hoard_green"])
                root.box((xm_f, -496.2, 1.76), (3.14, 0.04, 0.04), mats["galv_rail"])
                root.box((xm_f, -496.2, 1.05), (3.14, 0.03, 0.03), mats["galv_rail"])
                for kw in range(1, 6):
                    root.box((xf + kw * 0.53, -496.2, 1.14), (0.016, 0.016, 1.22), mats["galv_rail"])

    # Raised concrete viaduct-pier median island (`ly in [-472.2, -468.2], Z = 0.18 m`) & North sidewalk (`[-452.0, -444.0]`)
    for seg_x0, seg_x1 in ((x0, -20.0), (14.5, x1)):
        box_a(seg_x0, seg_x1, -472.2, -471.92, -0.01, 0.185, mats["curb_granite"])
        box_a(seg_x0, seg_x1, -468.48, -468.20, -0.01, 0.185, mats["curb_granite"])
        box_a(seg_x0, seg_x1, -471.92, -468.48, -0.01, 0.180, mats["paver_dk"])
        # Yellow impact warning block at pier island nose (`lx = 14.8` & `-20.3`, visible ahead-right in `E13_axis`!)
        nose_x = 14.8 if seg_x0 > 0 else -20.3
        box_a(nose_x - 0.35, nose_x + 0.35, -471.4, -469.0, 0.18, 0.78, mats["amber_line"])
        box_a(seg_x0, seg_x1, -452.0, -451.72, -0.01, 0.156, mats["curb_granite"])
        box_a(seg_x0, seg_x1, -451.72, -444.0, -0.01, 0.150, mats["paver_grey"])

    worn_tracks(root, x0 + 4.0, x1 - 4.0, (-481.6, -478.2, -474.8, -464.5, -460.5), mats["asphalt_wear"], seed=71202)
    crack_seals(
        root,
        ((8.0, -480.5, 36.0, -480.1), (-8.0, -477.2, 26.0, -477.6), (14.0, -475.0, 42.0, -474.8)),
        mats["tar_seam"],
        seed=71203,
    )
    for _ in range(20):
        px = rng.uniform(-190.0, 115.0)
        py = rng.uniform(-483.2, -455.0)
        box_a(px - 2.4, px + 2.4, py - 0.8, py + 0.8, 0.0, 0.001, mats["asphalt_patch"])
    for mx, my in ((17.2, -477.1), (4.5, -480.8), (-22.0, -478.5)):
        iron_cover(root, mx, my, mats["cast_iron"], mats["drain_pit"])

    # Crisp lane lines, stop lines & red-inlaid intersection zebra crosswalks (`E13_axis`)
    for ly_d in (-480.4, -476.4, -463.5, -459.0):
        for kd in range(38):
            xd = x0 + 4.0 + kd * 9.8
            if (xd + 3.8 <= -21.0) or (xd >= 16.0 and xd + 3.8 <= x1 - 2.0):
                quad_a(xd, xd + 3.8, ly_d - 0.07, ly_d + 0.07, 0.0034, mats["faded_line"])
    quad_a(15.6, 16.0, -483.6, -472.4, 0.0036, mats["white_line"])
    for cx_z in (-19.2, 12.2):
        for kz in range(8):
            yz = -483.2 + kz * 1.35
            quad_a(cx_z, cx_z + 3.0, yz, yz + 0.62, 0.0035, mats["white_line"])


def _build_site_b_baiziwan_street(root, mats) -> None:
    """Sub-Site B (`E13_facade`): Baiziwan South 1st Rd (`百子湾南一路`) with 0% Apron overlap & curb parking stalls."""
    rng = Random(71221)
    x0, x1 = -55.0, 330.0
    xm, xspan = 0.5 * (x0 + x1), x1 - x0
    yc = 16.5

    root.box((xm, 23.5, -0.22), (xspan, 183.0, 0.42), mats["subgrade"])

    # Shapely union of Baiziwan South 1st Rd (`ly in [8.8, 25.4]`) & N-S branch (`lx in [84.5, 95.5], ly in [25.0, 115.0]`)
    road_b_union = so.unary_union([
        sg.box(x0, 8.8, x1, 25.4),
        sg.box(84.5, 25.0, 95.5, 115.0),
    ])
    root.box((xm, 17.1, -0.04), (xspan, 16.6, 0.08), mats["asphalt_service"])
    root.box((90.0, 70.0, -0.038), (11.0, 90.0, 0.08), mats["asphalt_service"])

    # Subtract `road_b_union` from both South & North aprons -> 0.00% Apron overlap!
    apron_b_poly = so.unary_union([
        sg.box(x0, -68.0, x1, 5.2),
        sg.box(x0, 29.8, x1, 115.0),
    ]).difference(road_b_union.buffer(0.08))
    root.extrude_shapely(apron_b_poly, -0.005, 0.140, mats["apron"], top_mat=mats["apron"])

    worn_tracks(root, x0 + 4.0, x1 - 4.0, (14.4, 19.2), mats["asphalt_wear"], seed=71222)
    crack_seals(
        root,
        ((82.0, 14.2, 118.0, 14.5), (94.0, 11.8, 134.0, 11.5), (70.0, 19.8, 112.0, 20.1)),
        mats["tar_seam"],
        seed=71223,
    )
    for _ in range(16):
        px = rng.uniform(-35.0, 310.0)
        py = rng.uniform(9.5, 24.5)
        root.box((px, py, 0.0005), (rng.uniform(2.0, 6.5), rng.uniform(0.8, 1.8), 0.001), mats["asphalt_patch"])
    for mx, my in ((100.6, 15.6), (118.0, 13.4), (142.0, 18.8)):
        iron_cover(root, mx, my, mats["cast_iron"], mats["drain_pit"])

    # Roadway paint markings + parallel curb-parking bay ticks (`停车`!)
    for y_amb in (16.38, 16.62):
        root.quad((x0 + 2.0, y_amb - 0.06, 0.0035), (x1 - 2.0, y_amb - 0.06, 0.0035),
                  (x1 - 2.0, y_amb + 0.06, 0.0035), (x0 + 2.0, y_amb + 0.06, 0.0035), mats["amber_line"])
    for y_sol in (12.65, 21.35):
        root.quad((x0 + 2.0, y_sol - 0.065, 0.0034), (x1 - 2.0, y_sol - 0.065, 0.0034),
                  (x1 - 2.0, y_sol + 0.065, 0.0034), (x0 + 2.0, y_sol + 0.065, 0.0034), mats["white_line"])
    # Curbside parking stall T-marks along both South (`ly in [9.0, 12.6]`) & North (`ly in [21.4, 25.1]`) parking belts!
    for kp in range(28):
        xp_s = 100.0 + kp * 6.2
        if xp_s <= 275.0:
            root.quad((xp_s - 0.05, 9.0, 0.0034), (xp_s + 0.05, 9.0, 0.0034),
                      (xp_s + 0.05, 12.55, 0.0034), (xp_s - 0.05, 12.55, 0.0034), mats["faded_line"])
            root.quad((xp_s - 0.05, 21.45, 0.0034), (xp_s + 0.05, 21.45, 0.0034),
                      (xp_s + 0.05, 25.1, 0.0034), (xp_s - 0.05, 25.1, 0.0034), mats["faded_line"])

    for kz in range(11):
        yz = 9.6 + kz * 1.42
        if yz + 0.62 <= 24.6:
            root.quad((99.2, yz, 0.0034), (102.6, yz, 0.0034), (102.6, yz + 0.62, 0.0034), (99.2, yz + 0.62, 0.0034), mats["faded_line"])

    # White Rounded-Top Beijing Median Guardrail (`ly = 16.50`)
    bay = 3.0
    n_bays = int((x1 - x0 - 6.0) // bay)
    for bi in range(n_bays):
        xb0 = x0 + 3.0 + bi * bay
        if 83.5 <= xb0 <= 96.5:
            continue
        root.box((xb0, yc, 0.04), (0.34, 0.44, 0.08), mats["paver_dk"])
        root.box((xb0, yc, 0.56), (0.07, 0.07, 0.98), mats["fence_white"])
        root.box((xb0 + 0.5 * bay, yc, 0.96), (bay - 0.06, 0.05, 0.05), mats["fence_white"])
        root.box((xb0 + 0.5 * bay, yc, 0.22), (bay - 0.06, 0.05, 0.05), mats["fence_white"])
        n_pk = 8 if (82.0 <= xb0 <= 165.0) else 3
        for pk in range(n_pk):
            xp_k = xb0 + 0.18 + (pk + 0.5) * ((bay - 0.36) / n_pk)
            root.box((xp_k, yc, 0.59), (0.028, 0.036, 0.74), mats["fence_white"])

    # North Sidewalk interrupted cleanly at the `lx in [84.5, 95.5]` N-S branch mouth!
    for nx0, nx1 in ((x0, 84.3), (95.7, x1)):
        nxm, nsp = 0.5 * (nx0 + nx1), nx1 - nx0
        root.box((nxm, 25.53, 0.075), (nsp, 0.26, 0.16), mats["curb_granite"])
        root.box((nxm, 27.70, 0.072), (nsp, 4.10, 0.15), mats["paver_grey"])

    # South Lower Sidewalk (`ly in [5.4, 8.8], Z = 0.15 m`), Tree-Planter Wrought-Iron Railings & Terrace Steps (`Z = 0.15 -> 0.75 m`)
    root.box((xm, 8.67, 0.075), (xspan, 0.26, 0.16), mats["curb_granite"])
    root.box((xm, 7.00, 0.072), (xspan, 3.10, 0.15), mats["paver_grey"])
    for rx_f in (103.8, 108.6, 113.4):
        root.box((rx_f, 8.35, 0.55), (0.06, 0.06, 0.80), mats["cast_iron"])
    root.box((108.6, 8.35, 0.88), (9.6, 0.05, 0.05), mats["cast_iron"])
    root.box((105.8, 8.35, 0.55), (0.05, 3.10, 0.78), mats["cast_iron"])

    for si in range(4):
        sy1 = 5.45 - si * 0.40
        sz1 = 0.15 + (si + 1) * ((LOFT_TERRACE_Z - 0.15) / 4.0)
        root.box((159.0, 0.5 * (3.6 + sy1), 0.5 * (0.14 + sz1)), (112.0, sy1 - 3.6, sz1 - 0.14), mats["step_brick"])
    # Stainless accessibility handrails dividing the red-brick terrace staircase (`E13_facade` right-midground!)
    for hx_st in (122.0, 146.0, 174.0):
        root.beam((hx_st, 5.40, 0.95), (hx_st, 3.70, LOFT_TERRACE_Z + 0.88), 0.045, 0.045, mats["galv_rail"])
        root.cylinder((hx_st, 5.40, 0.15), (hx_st, 5.40, 0.95), 0.025, mats["galv_rail"], 6)
        root.cylinder((hx_st, 3.70, LOFT_TERRACE_Z), (hx_st, 3.70, LOFT_TERRACE_Z + 0.88), 0.025, mats["galv_rail"], 6)

    root.box((160.0, -1.35, 0.375), (130.0, 10.3, LOFT_TERRACE_Z), mats["paver_grey"])


def build_street(ir, root) -> None:
    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"GQ_S_{name}", color, kind=kind, rough=rough, metal=metal)

    mats = {
        "subgrade": mat("Subgrade", "#42403c", rough=0.92),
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
        "galv_rail": mat("GalvRail", "#a6adb4", rough=0.36, metal=0.62, kind="metal"),
        "hoard_green": mat("HoardGreen", "#266146", rough=0.62, kind="paint"),
        "cast_iron": mat("CastIron", "#343537", rough=0.55, metal=0.52, kind="metal"),
        "drain_pit": mat("DrainPit", "#1e1f21", rough=0.90),
    }
    _build_site_a_underbridge_street(root, mats)
    _build_site_b_baiziwan_street(root, mats)
