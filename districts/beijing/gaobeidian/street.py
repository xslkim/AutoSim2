"""Two separate road & plaza ground corridors for BJ06 C11 `gaobeidian` (~912 m apart, never merged!).

Frame: `origin = (5500.0, -1500.0, 0.0), rotation_deg = 0.0` (`core`: `lx, ly in [-500, +500]`).
  - `site_a_scope(root)`: anchored at `(136.5, 397.9, 0.0)`, yaw `+6.20 deg` (`E12_axis` heading `83.80 deg`).
    Local `+X` = ENE along eastbound service road (`xa in [-95, +238]`), `+Y` = NNW toward Jingtong Expressway
    & Batong Line viaduct (`ya in [-52, +66]`), `-Y` = SSE toward white-limed tree sidewalk & green park berm.
  - `site_b_scope(root)`: anchored at `(-317.0, -393.5, 0.0)`, yaw `-2.59 deg` (`E12_facade` heading `92.59 deg`).
    Local `+X` = ESE through the `高碑店古家具街` central archway (`xb in [-92, +192]`), `yb in [-84, +92]`.
"""
from __future__ import annotations

import math
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

SITE_A_ORIGIN = (136.5, 397.9, 0.0)
SITE_A_YAW = math.radians(6.20)

SITE_B_ORIGIN = (-317.0, -393.5, 0.0)
SITE_B_YAW = math.radians(-2.59)


def site_a_scope(root):
    return root.child(SITE_A_ORIGIN, SITE_A_YAW)


def site_b_scope(root):
    return root.child(SITE_B_ORIGIN, SITE_B_YAW)


def _build_site_a_corridor(sa, mats) -> None:
    """Sub-Site A (`E12_axis`): Eastbound auxiliary service road, galvanized mesh barrier, expressway & park berm."""
    rng = Random(61101)
    xa0, xa1 = -95.0, 238.0
    xam, xspan = 0.5 * (xa0 + xa1), xa1 - xa0

    # Subgrade seal across entire Sub-Site A (`ya in [-52.0, +66.0]`)
    sa.box((xam, 7.0, -0.22), (xspan, 118.0, 0.42), mats["subgrade"])

    # 1. Foreground Eastbound Auxiliary Service Road (`辅路`, `ya in [-5.20, +1.95], Z = 0.00 m`)
    sa.box((xam, -1.625, -0.04), (xspan, 7.15, 0.08), mats["asphalt_service"])
    worn_tracks(sa, xa0 + 3.0, xa1 - 3.0, (-0.15, -3.35), mats["asphalt_wear"], seed=61102)
    crack_seals(
        sa,
        ((-18.0, -0.8, 16.0, -0.6), (12.0, -2.4, 48.0, -2.6), (34.0, 0.5, 76.0, 0.3)),
        mats["tar_seam"],
        seed=61103,
    )
    for _ in range(18):
        px = rng.uniform(-70.0, 220.0)
        py = rng.uniform(-4.7, 1.4)
        sa.box((px, py, 0.0005), (rng.uniform(2.5, 8.0), rng.uniform(0.8, 1.9), 0.001), mats["asphalt_patch"])
    for mx, my in ((9.5, -2.8), (32.0, -0.6), (64.0, -3.1)):
        iron_cover(sa, mx, my, mats["cast_iron"], mats["drain_pit"])

    # Crisp solid white motor/non-motorized lane divider at `ya = -1.78` & left curb line at `ya = +1.68` (`E12_axis`!)
    sa.quad((xa0 + 1.0, -1.85, 0.0034), (xa1 - 1.0, -1.85, 0.0034), (xa1 - 1.0, -1.71, 0.0034), (xa0 + 1.0, -1.71, 0.0034), mats["white_line"])
    sa.quad((xa0 + 1.0, 1.62, 0.0034), (xa1 - 1.0, 1.62, 0.0034), (xa1 - 1.0, 1.75, 0.0034), (xa0 + 1.0, 1.75, 0.0034), mats["white_line"])
    sa.quad((xa0 + 1.0, -4.98, 0.0034), (xa1 - 1.0, -4.98, 0.0034), (xa1 - 1.0, -4.85, 0.0034), (xa0 + 1.0, -4.85, 0.0034), mats["faded_line"])

    # 2. Left (`+Y`) Curb Divider Strip (`ya in [+1.95, +4.35], Z = 0.16 m`) & Galvanized Wire-Mesh Fence (`E12_axis` left!)
    sa.box((xam, 2.08, 0.08), (xspan, 0.26, 0.18), mats["curb_granite"])
    sa.box((xam, 3.18, 0.075), (xspan, 2.00, 0.17), mats["paver_grey"])
    sa.box((xam, 4.26, 0.08), (xspan, 0.24, 0.18), mats["curb_alt"])

    # Continuous galvanized steel post-and-mesh isolation fence along `ya = +2.36` (`Z = 0.16..1.88 m`)
    bay = 3.0
    n_bays = int((xa1 - xa0 - 4.0) // bay)
    for bi in range(n_bays + 1):
        px = xa0 + 2.0 + bi * bay
        sa.box((px, 2.36, 1.02), (0.055, 0.055, 1.72), mats["galv_steel"])
        if bi < n_bays:
            cx_b = px + 0.5 * bay
            for zr in (0.30, 1.04, 1.84):
                sa.box((cx_b, 2.36, zr), (bay - 0.05, 0.036, 0.038), mats["galv_steel"])
            # Fine vertical wire-mesh mullions near camera (`xa in [-22, +78]`), sparser further out
            n_w = 11 if (-22.0 <= px <= 78.0) else 4
            for wi in range(1, n_w):
                wx_p = px + wi * (bay / n_w)
                sa.box((wx_p, 2.36, 1.07), (0.014, 0.014, 1.52), mats["fence_wire"])
    # Secondary inner crash guardrail along expressway edge (`ya = +4.15, Z = 0.16..0.82 m`)
    sa.box((xam, 4.10, 0.64), (xspan - 2.0, 0.08, 0.26), mats["galv_steel"])
    for gx_i in range(int(xa0) + 3, int(xa1) - 2, 4):
        sa.box((float(gx_i), 4.14, 0.42), (0.08, 0.08, 0.54), mats["galv_steel"])

    # Concrete Jersey safety barrier blocks painted white/yellow (`xa in [8.0, 42.0], ya = +3.65`, `E12_axis` left-mid!)
    for jb_i in range(10):
        jx = 10.0 + jb_i * 3.1
        sa.box((jx, 3.65, 0.52), (2.95, 0.48, 0.72), mats["jersey_white"] if jb_i % 2 == 0 else mats["sign_yellow"])

    # Yellow roadside warning plaque (`京通快速路 严禁行人`, `xa = 15.8, ya = 2.48`, prominent in `E12_axis` left!)
    sa.cylinder((15.8, 2.48, 0.16), (15.8, 2.48, 2.85), 0.045, mats["galv_steel"], 8)
    sa.box((15.8, 2.48, 2.22), (0.82, 0.06, 1.24), mats["sign_yellow"])
    sa.text_3d("京通快速", (15.74, 2.48, 2.46), 0.17, mats["tar_seam"], local_yaw=-1.5707963, max_width=0.70, bold=True, depth=0.02)
    sa.text_3d("严禁行人", (15.74, 2.48, 2.02), 0.17, mats["tar_seam"], local_yaw=-1.5707963, max_width=0.70, bold=True, depth=0.02)

    # 3. Jingtong Expressway Dual 3-Lane Main Carriageways (`ya in [+4.35, +25.65], Z = 0.08 m`)
    sa.box((xam, 15.00, 0.02), (xspan, 21.30, 0.12), mats["asphalt_main"])
    worn_tracks(sa, xa0 + 4.0, xa1 - 4.0, (6.2, 9.6, 13.0, 17.0, 20.4, 23.8), mats["asphalt_wear"], seed=61105)
    # Central Expressway Concrete Jersey Barrier (`ya = 15.00, Z = 0.08..0.98 m`)
    sa.box((xam, 15.00, 0.53), (xspan, 0.56, 0.90), mats["jersey_conc"])
    for ly_d in (7.9, 11.3, 18.7, 22.1):
        for kd in range(32):
            xd = xa0 + 3.0 + kd * 10.2
            if xd + 4.2 <= xa1 - 2.0:
                sa.quad((xd, ly_d - 0.07, 0.084), (xd + 4.2, ly_d - 0.07, 0.084), (xd + 4.2, ly_d + 0.07, 0.084), (xd, ly_d + 0.07, 0.084), mats["white_line"])

    # Verge under & behind Batong Line Elevated Viaduct (`ya in [+25.65, +65.5], Z = 0.12 m`)
    sa.box((xam, 45.5, 0.04), (xspan, 39.8, 0.16), mats["park_earth"])

    # 4. Right (`-Y`) Granite Curb, Brick Sidewalk (`ya in [-9.80, -5.20], Z = 0.16 m`) & Sloped Park Berm (`ya in [-51.5, -9.80]`)
    sa.box((xam, -5.33, 0.08), (xspan, 0.26, 0.18), mats["curb_granite"])
    sa.box((xam, -7.58, 0.075), (xspan, 4.26, 0.17), mats["paver_grey"])
    sa.quad((xa0 + 2.0, -7.92, 0.163), (xa1 - 2.0, -7.92, 0.163), (xa1 - 2.0, -7.56, 0.163), (xa0 + 2.0, -7.56, 0.163), mats["tactile_yel"])
    sa.box((xam, -9.82, 0.13), (xspan, 0.24, 0.28), mats["curb_alt"])
    # Gentle winter-grass & earth park embankment rising along right side (`E12_axis` right!)
    berm_pts = [
        (xa0, -9.90, 0.18), (xa1, -9.90, 0.18), (xa1, -24.0, 1.45), (xa0, -24.0, 1.45),
        (xa1, -51.5, 1.65), (xa0, -51.5, 1.65),
    ]
    sa.mesh(berm_pts, ((0, 1, 2, 3), (3, 2, 4, 5)), mats["park_grass"])


def _build_site_b_plaza_and_street(sb, mats) -> None:
    """Sub-Site B (`E12_facade`): Gaobeidian Classical Furniture Street forecourt plaza, curved brick island & inner street."""
    rng = Random(61121)
    xb0, xb1 = -92.0, 192.0
    xbm, xspan = 0.5 * (xb0 + xb1), xb1 - xb0

    # Subgrade seal across entire Sub-Site B (`yb in [-84.0, +92.0]`)
    sb.box((xbm, 4.0, -0.22), (xspan, 176.0, 0.42), mats["subgrade"])

    # 1. Forecourt Plaza west of Gatehouse (`xb in [-90.0, +24.5], yb in [-82.0, +90.0], Z = 0.00 m`)
    # Broad sun-bleached light warm-grey concrete/asphalt forecourt matching `E12_facade` foreground!
    sb.box((-32.75, 4.0, -0.04), (114.5, 172.0, 0.08), mats["plaza_conc"])
    # North-South approach road (`w869129791` west of forecourt, `xb in [-56.0, -42.0]`)
    sb.box((-49.0, 4.0, -0.038), (14.0, 172.0, 0.08), mats["asphalt_service"])
    worn_tracks(sb, -38.0, 150.0, (-0.4, 2.2), mats["asphalt_wear"], seed=61122)
    crack_seals(
        sb,
        ((-12.0, -2.5, 18.0, -1.8), (-4.0, 4.2, 20.0, 3.6), (2.0, -8.5, 22.0, -7.8)),
        mats["tar_seam"],
        seed=61123,
    )
    for _ in range(14):
        px = rng.uniform(-25.0, 22.0)
        py = rng.uniform(-28.0, 28.0)
        sb.box((px, py, 0.0006), (rng.uniform(2.2, 6.5), rng.uniform(1.6, 4.5), 0.0012), mats["plaza_patch"])

    # 2. Curved Grey-Brick Pedestrian Sidewalk Island in Lower-Right Foreground (`E12_facade` bottom-right!)
    # Rounded nose at `(xb = +4.2, yb = -5.4)` sweeping east & south across `xb in [3.5, 22.0], yb in [-38.0, -3.6], Z = 0.14 m`
    arc_outer, arc_inner = [], []
    n_arc = 12
    cx_r, cy_r, rad_r = 9.2, -9.6, 6.0
    for k in range(n_arc + 1):
        ang = math.pi * (0.5 + 0.5 * k / n_arc)  # 90 deg -> 180 deg (NW rounded corner!)
        arc_outer.append((cx_r + rad_r * math.cos(ang), cy_r + rad_r * math.sin(ang)))
        arc_inner.append((cx_r + (rad_r - 0.28) * math.cos(ang), cy_r + (rad_r - 0.28) * math.sin(ang)))
    island_outer = [(21.5, -3.6)] + arc_outer + [(3.2, -38.0), (21.5, -38.0)]
    island_paver = [(21.5, -3.88)] + arc_inner + [(3.48, -38.0), (21.5, -38.0)]
    sb.prism(island_outer, -0.01, 0.144, mats["curb_granite"])
    sb.prism(island_paver, 0.00, 0.148, mats["brick_paver"])
    # Matching left/north sidewalk apron beyond `yb = +35.0` & south yard beyond `yb = -38.0`
    sb.box((-10.0, 62.5, 0.07), (72.0, 54.0, 0.15), mats["paver_grey"])
    sb.box((-10.0, -60.0, 0.07), (72.0, 44.0, 0.15), mats["paver_grey"])

    # 3. Inner Antique Furniture Commercial Street (`w1442491641`, `xb in [+22.0, +190.0]`, seen through central archway!)
    # Central carriageway (`yb in [-5.5, +5.5], Z = 0.00 m`) + flanking raised grey-brick shopfront sidewalks (`Z = 0.15 m`)
    sb.box((106.0, 0.0, -0.038), (168.0, 11.2, 0.08), mats["asphalt_service"])
    for side in (-1.0, 1.0):
        sb.box((108.5, side * 5.75, 0.075), (156.0, 0.30, 0.16), mats["curb_granite"])
        sb.box((108.5, side * 8.10, 0.072), (156.0, 4.40, 0.15), mats["brick_paver"])
        sb.box((108.5, side * 46.0, 0.065), (164.0, 72.0, 0.14), mats["paver_grey"])


def build_street(ir, root) -> None:
    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"GBD_S_{name}", color, kind=kind, rough=rough, metal=metal)

    mats = {
        "subgrade": mat("Subgrade", "#43403b", rough=0.92),
        "asphalt_main": mat("AsphaltExpress", "#4b4e54", rough=0.83, kind="asphalt"),
        "asphalt_service": mat("AsphaltService", "#505359", rough=0.82, kind="asphalt"),
        "asphalt_patch": mat("AsphaltPatch", "#414449", rough=0.79, kind="asphalt"),
        "asphalt_wear": mat("AsphaltWear", "#3b3e43", rough=0.72, kind="asphalt"),
        "plaza_conc": mat("ForecourtConc", "#9d9a93", rough=0.82, kind="asphalt"),
        "plaza_patch": mat("ForecourtPatch", "#8d8a83", rough=0.85, kind="asphalt"),
        "tar_seam": mat("TarSeam", "#27282a", rough=0.56),
        "curb_granite": mat("CurbGranite", "#918e87", rough=0.76),
        "curb_alt": mat("CurbGraniteAlt", "#7f7c75", rough=0.79),
        "paver_grey": mat("PaverGrey", "#8c8982", rough=0.78),
        "brick_paver": mat("BrickPaver", "#86827b", rough=0.80),
        "white_line": mat("WhiteLine", "#e4e1d8", rough=0.62, kind="paint"),
        "faded_line": mat("FadedArrow", "#c4c1b8", rough=0.68, kind="paint"),
        "tactile_yel": mat("TactileYellow", "#d4a234", rough=0.64, kind="paint"),
        "galv_steel": mat("GalvSteel", "#9fa6ad", rough=0.38, metal=0.64, kind="metal"),
        "fence_wire": mat("FenceWire", "#7d848b", rough=0.45, metal=0.55, kind="metal"),
        "jersey_conc": mat("JerseyConc", "#8e8c86", rough=0.80),
        "jersey_white": mat("JerseyWhite", "#dedcd5", rough=0.65, kind="paint"),
        "sign_yellow": mat("SignYellow", "#e2ad26", rough=0.42, kind="paint"),
        "park_grass": mat("WinterParkGrass", "#6d684f", rough=0.90),
        "park_earth": mat("ParkEarth", "#595246", rough=0.92),
        "cast_iron": mat("CastIron", "#464340", rough=0.60, metal=0.52, kind="metal"),
        "drain_pit": mat("DrainPit", "#1f2022", rough=0.90),
    }
    _build_site_a_corridor(site_a_scope(root), mats)
    _build_site_b_plaza_and_street(site_b_scope(root), mats)
