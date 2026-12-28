"""BJ07 C11 `gaobeidian` street upgrade — Real recessed tree pits (`E12_axis`) & non-Apron paving audit (`E12_facade`).

Preserves `SITE_A_ORIGIN`, `SITE_A_YAW`, `SITE_B_ORIGIN`, `SITE_B_YAW`, `site_a_scope`, `site_b_scope`, and
`build_street(ir, root)` for `districts/beijing/gaobeidian/build.py`.
Two geographically distinct corridors (~912.15 m apart inside `[5000, -2000, 6000, -1000]`):
  - Sub-Site A (`E12_axis`): Jingtong Expressway service road & main lanes (~830 m south of OSM Jingtong centerline;
    isolated corridor preserved without cross-cell mainline merging). Adds authentic recessed granite tree pits
    (`ya = -6.15`, `0.95 m` back from road edge) along the tree-pit belt and eastbound `东` directional road arrow.
  - Sub-Site B (`E12_facade`): Gaobeidian Classical Furniture Street forecourt & inner street. Audits all non-Apron
    raised brick/stone pavings via Shapely `road_b_union` difference and trims the lower-right curved herringbone
    brick sidewalk island to its true foreground footprint (`xb <= 13.2`), freeing the `Z = 0.00 m` forecourt parking
    apron in front of the right 2F wing so parked vehicles & tree pits ground cleanly without wheel sinking!
"""
from __future__ import annotations

import math
from random import Random
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

SITE_A_ORIGIN = (136.5, 397.9, 0.0)
SITE_A_YAW = math.radians(6.20)

SITE_B_ORIGIN = (-317.0, -393.5, 0.0)
SITE_B_YAW = math.radians(-2.59)

# Shared curbside tree-pit stations along Sub-Site A (`ya = -6.15`):
# Keeps `xa in (-13.8, +5.2)` open beside `Offset` `(-7.12, -5.36)` while placing the first foreground right trunk
# at `xa = +5.2` (matching `E12_axis` lower-right trunk & standing 12.35 m ahead of `Offset` with zero lens block!).
SITE_A_TREE_XS = (
    -63.0, -54.5, -46.0, -37.5, -29.0, -21.0, -13.8,
    5.2, 13.0, 20.8, 28.6, 36.4, 44.2, 52.0, 60.0, 68.0, 76.0, 84.0,
    92.5, 101.0, 109.5, 118.0, 126.5, 135.0, 144.0, 153.0, 162.0, 171.0,
    180.0, 189.0, 198.0, 207.0, 216.0, 225.0,
)

SITE_B_FORECOURT_TREES = (
    (18.6, 20.5, 0.78),
    (18.6, -19.2, 0.76),
    (18.8, -27.2, 0.76),
    (19.0, -34.5, 0.80),
)


def site_a_scope(root):
    return root.child(SITE_A_ORIGIN, SITE_A_YAW)


def site_b_scope(root):
    return root.child(SITE_B_ORIGIN, SITE_B_YAW)


def _build_site_a_corridor(sa, mats) -> None:
    """Sub-Site A (`E12_axis`): Eastbound auxiliary service road, recessed tree pits, mesh barrier, expressway & berm."""
    rng = Random(71101)
    xa0, xa1 = -95.0, 238.0
    xam, xspan = 0.5 * (xa0 + xa1), xa1 - xa0

    # Subgrade seal across entire Sub-Site A (`ya in [-52.0, +66.0]`)
    sa.box((xam, 7.0, -0.22), (xspan, 118.0, 0.42), mats["subgrade"])

    # 1. Foreground Eastbound Auxiliary Service Road (`辅路`, `ya in [-5.20, +1.95], Z = 0.00 m`)
    sa.box((xam, -1.625, -0.04), (xspan, 7.15, 0.08), mats["asphalt_service"])
    worn_tracks(sa, xa0 + 3.0, xa1 - 3.0, (-0.15, -3.35), mats["asphalt_wear"], seed=71102)
    crack_seals(
        sa,
        ((-18.0, -0.8, 16.0, -0.6), (12.0, -2.4, 48.0, -2.6), (34.0, 0.5, 76.0, 0.3)),
        mats["tar_seam"],
        seed=71103,
    )
    for _ in range(18):
        px = rng.uniform(-70.0, 220.0)
        py = rng.uniform(-4.7, 1.4)
        sa.box((px, py, 0.0005), (rng.uniform(2.5, 8.0), rng.uniform(0.8, 1.9), 0.001), mats["asphalt_patch"])
    for mx, my in ((9.5, -2.8), (32.0, -0.6), (64.0, -3.1)):
        iron_cover(sa, mx, my, mats["cast_iron"], mats["drain_pit"])

    # Crisp solid white motor/non-motorized lane divider at `ya = -1.78` & curb edge lines (`E12_axis`!)
    sa.quad((xa0 + 1.0, -1.85, 0.0034), (xa1 - 1.0, -1.85, 0.0034), (xa1 - 1.0, -1.71, 0.0034), (xa0 + 1.0, -1.71, 0.0034), mats["white_line"])
    sa.quad((xa0 + 1.0, 1.62, 0.0034), (xa1 - 1.0, 1.62, 0.0034), (xa1 - 1.0, 1.75, 0.0034), (xa0 + 1.0, 1.75, 0.0034), mats["white_line"])
    sa.quad((xa0 + 1.0, -4.98, 0.0034), (xa1 - 1.0, -4.98, 0.0034), (xa1 - 1.0, -4.85, 0.0034), (xa0 + 1.0, -4.85, 0.0034), mats["faded_line"])
    # Straight directional pavement arrows along auxiliary motor lane
    for ax_arr in (18.0, 74.0, 138.0):
        sa.quad((ax_arr, -0.22, 0.0035), (ax_arr + 3.0, -0.22, 0.0035), (ax_arr + 3.0, -0.02, 0.0035), (ax_arr, -0.02, 0.0035), mats["faded_line"])
        sa.poly3d([(ax_arr + 3.0, -0.44, 0.0035), (ax_arr + 4.4, -0.12, 0.0035), (ax_arr + 3.0, 0.20, 0.0035)], mats["faded_line"])

    # 2. Left (`+Y`) Curb Divider Strip (`ya in [+1.95, +4.35], Z = 0.16 m`) & Galvanized Wire-Mesh Fence (`E12_axis` left!)
    sa.box((xam, 2.08, 0.08), (xspan, 0.26, 0.18), mats["curb_granite"])
    sa.box((xam, 3.18, 0.075), (xspan, 2.00, 0.17), mats["paver_grey"])
    sa.box((xam, 4.26, 0.08), (xspan, 0.24, 0.18), mats["curb_alt"])

    bay = 3.0
    n_bays = int((xa1 - xa0 - 4.0) // bay)
    for bi in range(n_bays + 1):
        px = xa0 + 2.0 + bi * bay
        sa.box((px, 2.36, 1.02), (0.055, 0.055, 1.72), mats["galv_steel"])
        if bi < n_bays:
            cx_b = px + 0.5 * bay
            for zr in (0.30, 1.04, 1.84):
                sa.box((cx_b, 2.36, zr), (bay - 0.05, 0.036, 0.038), mats["galv_steel"])
            n_w = 11 if (-22.0 <= px <= 78.0) else 4
            for wi in range(1, n_w):
                wx_p = px + wi * (bay / n_w)
                sa.box((wx_p, 2.36, 1.07), (0.014, 0.014, 1.52), mats["fence_wire"])
    sa.box((xam, 4.10, 0.64), (xspan - 2.0, 0.08, 0.26), mats["galv_steel"])
    for gx_i in range(int(xa0) + 3, int(xa1) - 2, 4):
        sa.box((float(gx_i), 4.14, 0.42), (0.08, 0.08, 0.54), mats["galv_steel"])

    for jb_i in range(10):
        jx = 10.0 + jb_i * 3.1
        sa.box((jx, 3.65, 0.52), (2.95, 0.48, 0.72), mats["jersey_white"] if jb_i % 2 == 0 else mats["sign_yellow"])

    # Yellow roadside warning plaque (`京通快速 严禁行人`, `xa = 15.8, ya = 2.48`)
    sa.cylinder((15.8, 2.48, 0.16), (15.8, 2.48, 2.85), 0.045, mats["galv_steel"], 8)
    sa.box((15.8, 2.48, 2.22), (0.82, 0.06, 1.24), mats["sign_yellow"])
    sa.text_3d("京通快速", (15.74, 2.48, 2.46), 0.17, mats["tar_seam"], local_yaw=-1.5707963, max_width=0.70, bold=True, depth=0.02)
    sa.text_3d("严禁行人", (15.74, 2.48, 2.02), 0.17, mats["tar_seam"], local_yaw=-1.5707963, max_width=0.70, bold=True, depth=0.02)

    # 3. Jingtong Expressway Dual 3-Lane Main Carriageways (`ya in [+4.35, +25.65], Z = 0.08 m`)
    sa.box((xam, 15.00, 0.02), (xspan, 21.30, 0.12), mats["asphalt_main"])
    worn_tracks(sa, xa0 + 4.0, xa1 - 4.0, (6.2, 9.6, 13.0, 17.0, 20.4, 23.8), mats["asphalt_wear"], seed=71105)
    sa.box((xam, 15.00, 0.53), (xspan, 0.56, 0.90), mats["jersey_conc"])
    for ly_d in (7.9, 11.3, 18.7, 22.1):
        for kd in range(32):
            xd = xa0 + 3.0 + kd * 10.2
            if xd + 4.2 <= xa1 - 2.0:
                sa.quad((xd, ly_d - 0.07, 0.084), (xd + 4.2, ly_d - 0.07, 0.084), (xd + 4.2, ly_d + 0.07, 0.084), (xd, ly_d + 0.07, 0.084), mats["white_line"])

    # Verge under & behind Batong Line Elevated Viaduct (`ya in [+25.65, +65.5], Z = 0.12 m`)
    sa.box((xam, 45.5, 0.04), (xspan, 39.8, 0.16), mats["park_earth"])

    # 4. Right (`-Y`) Granite Curb, Recessed Tree-Pit Sidewalk (`树池带 ya = -6.15`, `ya in [-9.85, -5.20], Z = 0.16 m`) & Park Berm
    sa.box((xam, -5.33, 0.08), (xspan, 0.26, 0.18), mats["curb_granite"])
    # Outer pedestrian walkway (`ya in [-9.72, -6.78], Z = 0.16 m`) + inner curb apron (`ya in [-5.54, -5.46]`)
    sa.box((xam, -8.25, 0.075), (xspan, 2.94, 0.17), mats["paver_grey"])
    sa.box((xam, -5.50, 0.075), (xspan, 0.10, 0.17), mats["paver_grey"])
    # Tree-pit strip (`ya in [-6.78, -5.54]`): recessed dark soil pits (`1.16 x 1.16 m`) at each tree station, paved between pits!
    pit_boxes = [sg.box(tx - 0.56, -6.73, tx + 0.56, -5.57) for tx in SITE_A_TREE_XS]
    strip_paver = sg.box(xa0, -6.78, xa1, -5.54).difference(so.unary_union(pit_boxes))
    sa.extrude_shapely(strip_paver, -0.01, 0.160, mats["brick_paver"], top_mat=mats["brick_paver"])
    for tx in SITE_A_TREE_XS:
        # Recessed tree-pit soil bed (`Z = 0.132 m`) & four granite pit-border kerbs (`Z = 0.166 m`)
        sa.box((tx, -6.15, 0.066), (1.06, 1.06, 0.132), mats["pit_soil"])
        for dy_p in (-0.55, 0.55):
            sa.box((tx, -6.15 + dy_p, 0.083), (1.18, 0.08, 0.166), mats["curb_alt"])
        for dx_p in (-0.55, 0.55):
            sa.box((tx + dx_p, -6.15, 0.083), (0.08, 1.02, 0.166), mats["curb_alt"])

    sa.quad((xa0 + 2.0, -8.12, 0.163), (xa1 - 2.0, -8.12, 0.163), (xa1 - 2.0, -7.76, 0.163), (xa0 + 2.0, -7.76, 0.163), mats["tactile_yel"])
    sa.box((xam, -9.84, 0.13), (xspan, 0.24, 0.28), mats["curb_alt"])
    berm_pts = [
        (xa0, -9.92, 0.18), (xa1, -9.92, 0.18), (xa1, -24.0, 1.45), (xa0, -24.0, 1.45),
        (xa1, -51.5, 1.65), (xa0, -51.5, 1.65),
    ]
    sa.mesh(berm_pts, ((0, 1, 2, 3), (3, 2, 4, 5)), mats["park_grass"])


def _build_site_b_plaza_and_street(sb, mats) -> None:
    """Sub-Site B (`E12_facade`): Audited non-Apron paving, trimmed foreground brick island & flush `Z = 0.00` SUV parking apron."""
    rng = Random(71121)
    xb0, xb1 = -92.0, 192.0
    xbm, xspan = 0.5 * (xb0 + xb1), xb1 - xb0

    # Subgrade seal across entire Sub-Site B (`yb in [-84.0, +92.0]`)
    sb.box((xbm, 4.0, -0.22), (xspan, 176.0, 0.42), mats["subgrade"])

    # 1. Forecourt Plaza & Parking Apron west of Gatehouse (`xb in [-90.0, +24.5], yb in [-82.0, +90.0], Z = 0.00 m`)
    sb.box((-32.75, 4.0, -0.04), (114.5, 172.0, 0.08), mats["plaza_conc"])
    sb.box((-49.0, 4.0, -0.038), (14.0, 172.0, 0.08), mats["asphalt_service"])
    # Inner Antique Furniture Commercial Street carriageway (`xb in [+22.0, +190.0], yb in [-5.5, +5.5], Z = 0.00 m`)
    sb.box((106.0, 0.0, -0.038), (168.0, 11.0, 0.08), mats["asphalt_service"])

    worn_tracks(sb, -38.0, 168.0, (-0.5, 2.0), mats["asphalt_wear"], seed=71122)
    crack_seals(
        sb,
        ((-12.0, -2.5, 18.0, -1.8), (-4.0, 4.2, 20.0, 3.6), (2.0, -8.5, 22.0, -7.8)),
        mats["tar_seam"],
        seed=71123,
    )
    for _ in range(14):
        px = rng.uniform(-25.0, 21.5)
        py = rng.uniform(-26.0, 28.0)
        sb.box((px, py, 0.0006), (rng.uniform(2.2, 6.5), rng.uniform(1.6, 4.5), 0.0012), mats["plaza_patch"])

    # 2. Trimmed Curved Grey-Brick Sidewalk Island in Lower-Right Foreground (`审查非 Apron 铺装`!)
    #    Strictly confined to `xb in [2.6, 13.4], yb in [-38.0, -4.8]` (matching `E12_facade` bottom-right!),
    #    leaving `xb in [13.5, 22.4], yb in [-36.5, +35.5]` 100% flush at `Z = 0.00 m` for the right-wing SUV & forecourt!
    arc_nw, arc_nw_in = [], []
    cx_w, cy_w, r_w = 7.4, -9.6, 4.8
    for k in range(11):
        ang = math.pi * (1.0 - 0.5 * k / 10.0)  # 180 deg -> 90 deg
        arc_nw.append((cx_w + r_w * math.cos(ang), cy_w + r_w * math.sin(ang)))
        arc_nw_in.append((cx_w + (r_w - 0.26) * math.cos(ang), cy_w + (r_w - 0.26) * math.sin(ang)))
    arc_ne, arc_ne_in = [], []
    cx_e, cy_e, r_e = 9.8, -8.4, 3.6
    for k in range(9):
        ang = math.pi * (0.5 - 0.5 * k / 8.0)   # 90 deg -> 0 deg
        arc_ne.append((cx_e + r_e * math.cos(ang), cy_e + r_e * math.sin(ang)))
        arc_ne_in.append((cx_e + (r_e - 0.26) * math.cos(ang), cy_e + (r_e - 0.26) * math.sin(ang)))

    island_outer = [(2.6, -38.0)] + arc_nw + arc_ne + [(13.4, -38.0)]
    island_paver = [(2.86, -38.0)] + arc_nw_in + arc_ne_in + [(13.14, -38.0)]
    sb.prism(island_outer, -0.01, 0.142, mats["curb_granite"])
    sb.prism(island_paver, 0.00, 0.146, mats["brick_paver"])

    # Shopfront threshold stone plinth walk ONLY directly along the 2F classical wing bases (`xb in [22.45, 23.85]`)
    # leaving all 3 gatehouse portals (`yb in [-10.0, +10.0]`) & the entire SUV parking forecourt (`xb < 22.4`) at `Z = 0.00 m`!
    for wy_c in (23.2, -23.2):
        sb.box((23.15, wy_c, 0.068), (1.42, 23.2, 0.14), mats["curb_granite"])

    # Flush stone-curbed tree pits (`Z = 0.00..0.065 m`) on the `Z = 0.00 m` forecourt for the young winter saplings
    for tx_b, ty_b, _ in SITE_B_FORECOURT_TREES:
        sb.box((tx_b, ty_b, 0.032), (1.12, 1.12, 0.065), mats["curb_alt"])
        sb.box((tx_b, ty_b, 0.022), (0.92, 0.92, 0.045), mats["pit_soil"])

    # Shapely road/forecourt clearance union so outer north/south yards & inner sidewalks never overlap road/parking!
    road_b_clear = so.unary_union([
        sg.box(-56.2, -82.0, -41.8, 90.0),
        sg.box(-42.0, -37.5, 22.4, 35.5),
        sg.box(22.0, -5.55, 190.5, 5.55),
    ])
    outer_yards = so.unary_union([
        sg.box(-41.5, 36.0, 23.8, 89.5),
        sg.box(-41.5, -82.0, 23.8, -38.0),
    ]).difference(road_b_clear)
    sb.extrude_shapely(outer_yards, -0.01, 0.145, mats["paver_grey"], top_mat=mats["paver_grey"])

    # 3. Inner Antique Street Sidewalks (`xb in [31.2, 188.0], yb = ±5.55..10.2, Z = 0.15 m`) & Rear Courtyard Slabs
    for side in (-1.0, 1.0):
        sb.box((109.6, side * 5.68, 0.075), (156.8, 0.26, 0.16), mats["curb_granite"])
        sb.box((109.6, side * 8.05, 0.072), (156.8, 4.48, 0.15), mats["brick_paver"])
        sb.box((109.6, side * 46.5, 0.065), (160.0, 72.0, 0.14), mats["paver_grey"])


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
        "pit_soil": mat("TreePitSoil", "#473f35", rough=0.92),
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
