"""751 D-Park (C02 art751) — 751 North Rd Overhead Steam Pipelines, Lattice Supports & Curbs.

Local coordinate frame (`origin = (3145.0, 8278.0, 0.0)`, `rotation_deg = 0.0`):
  Tile bounds `bounds_xy_m = [3000, 8000, 4000, 9000]` -> local `lx in [-145.0, +855.0]`,
  `ly in [-278.0, +722.0]`. All core vertices stay strictly inside `lx in [-138.0, +228.0]`,
  `ly in [-110.0, +110.0]`.

Two georeferenced, non-conflated sectors:
  1. Primary Corridor — **751 North Road (`751北路`)** (`Main`, `Offset`, `Ref_ART_01_facade`,
     checked across `C02-F`, `C02-R`, and `C02-D` — `wide_stations_in_order = 1`):
     - 6.8 m E-W asphalt carriageway (`ly in [-3.40, +3.40]`, `Z = 0.00 m`) with `beijing_assets.road`
       `worn_tracks`, `crack_seals`, and `iron_cover`, south loading bay recess (`lx in [11.5, 29.5]`),
       low silver tubular bike rack, and east white U-hoop curb guardrail (`C02-F` foreground left).
     - Transverse overhead steel pipe bridge spanning across 751 North Rd at `lx = -18.5 m` (`Z_soffit = 5.35 m`,
       `C02-F` west vista) + west-north elevated steel catwalk platform (`lx in [-11.5, +3.6]`, `C02-R` left).
     - Giant insulated overhead steam main (`Z = 7.55 m, r = 0.49 m`) + piggybacked silver-grey companion
       pipe (`Z = 8.08 m, r = 0.13 m`) emerging from the north factory via a 90-deg mitered elbow at
       `lx = -2.2..+2.6 m` and running East along `ly = +4.05 m` (`0.65 m` setback north of `ly = +3.40`
       curb, `4.75 m` cantilever clearance south of `ly = +8.80` red-brick factory wall), supported on
       **curved steel saddle cradles (`管底鞍座`)** atop 4-leg X-braced rusted steel lattice towers at
       `lx = 4.75, 28.5, 52.5, 76.5, 102.0 m`.
     - Multi-step grey-brick raised platform (`多级青砖抬高台基`, `lx in [3.5, 16.1], Z = 0.0 -> 0.54 -> 0.72 m`
       with 3 grey-brick risers on its east end `C02-D`), where **left X-lattice pylon (`lx = 4.75`)**,
       **inclined rusted steel stair (`lx = 11.6 -> 5.7`)**, **wheelset axle artifact (`lx = 12.6`)**, and
       **right cylindrical tubular steel column (`lx = 14.45`)** all land cleanly on the brick platform!
  2. Separate Telephoto Detail Vignette — **751 Middle Street (`751中街`)** (`Ref_ART_02_closeup` at
     `(-25.6, -61.5, 2.45)`, `heading = 67.88 deg, pitch = 3.24 deg, hfov = 36.0 deg`):
     - Isolated behind the south A3 Hall (`ly in [-74.0, -34.0]`) so the `36 deg` summer closeup of
       3-tier mottled rusted pipes, shiny galvanized tracer pipe, pale-grey slender X-lattice post,
       and grassy verge is never conflated with a second wide-angle depth station on 751 North Rd.
"""

from __future__ import annotations

import math
from math import cos, pi, radians, sin
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

_LX_MIN, _LX_MAX = -138.0, 228.0
_LY_MIN, _LY_MAX = -110.0, 110.0

MIDDLE_ST_ORIGIN = (-25.6, -61.5, 0.0)
MIDDLE_ST_YAW = radians(22.12)  # +U aligns with heading_deg = 67.88 deg CW from North


def _build_jacketed_pipe(
    scope,
    xa: float,
    ya: float,
    xb: float,
    yb: float,
    zc: float,
    rad: float,
    drum_len: float,
    palette: list[int],
    seam_mat: int,
    flange_mat: int,
    *,
    segs: int = 20,
    strap_bands: bool = True,
) -> None:
    """Insulated industrial steam pipe with circumferential sheet-metal lap bands (`环向金属包箍接缝`)."""
    dx, dy = xb - xa, yb - ya
    total = math.hypot(dx, dy)
    if total < 0.05:
        return
    ux, uy = dx / total, dy / total
    n_drums = max(1, int(round(total / drum_len)))
    dl = total / n_drums
    prng = Random(int(round((xa + 220.0) * 29 + zc * 19 + rad * 97)))
    tone = prng.randrange(len(palette))
    for i in range(n_drums):
        s0, s1 = i * dl, (i + 1) * dl
        if i % 2 == 1:
            tone = (tone + prng.choice((1, len(palette) - 1))) % len(palette)
        r_eff = rad + (0.004 if (not strap_bands and i % 3 == 1) else 0.0)
        scope.cylinder((xa + ux * s0, ya + uy * s0, zc), (xa + ux * s1, ya + uy * s1, zc), r_eff, palette[tone], segs)
        if i > 0:
            w_band = 0.022 if strap_bands else 0.036
            r_band = rad + (0.010 if strap_bands else 0.016)
            m_band = seam_mat if (strap_bands or i % 4 != 0) else flange_mat
            scope.cylinder(
                (xa + ux * (s0 - w_band), ya + uy * (s0 - w_band), zc),
                (xa + ux * (s0 + w_band), ya + uy * (s0 + w_band), zc),
                r_band,
                m_band,
                segs,
            )


def _pipe_saddle(scope, tx: float, py: float, pz: float, rad: float, width_x: float, saddle_mat: int) -> None:
    """Curved steel U-cradle & web bolster under an overhead steam pipe (`管底鞍座`)."""
    z_bed = pz - rad - 0.045
    scope.box((tx, py, z_bed + 0.02), (width_x, rad * 1.45, 0.05), saddle_mat)
    for ang_i in range(-3, 3):
        a0 = radians(-90 + ang_i * 22)
        a1 = radians(-90 + (ang_i + 1) * 22)
        y0, z0 = py + cos(a0) * (rad + 0.020), pz + sin(a0) * (rad + 0.020)
        y1, z1 = py + cos(a1) * (rad + 0.020), pz + sin(a1) * (rad + 0.020)
        for sx in (-0.38 * width_x, 0.38 * width_x):
            scope.beam((tx + sx, y0, z0), (tx + sx, y1, z1), 0.065, 0.042, saddle_mat)


def _build_middle_street_closeup_pipes(root, m: dict[str, int]) -> None:
    """751 Middle Street (`751中街`, `Ref_ART_02_closeup`) 3-tier rusted pipes & pale-grey X-lattice truss."""
    zj = root.child(MIDDLE_ST_ORIGIN, MIDDLE_ST_YAW)

    # Sub-grade pad, foreground lane & green summer grass verge (`ART_02_closeup` bottom!)
    zj.box((11.0, 0.0, -0.14), (34.0, 22.0, 0.24), m["subgrade"])
    zj.box((2.0, 0.0, -0.04), (14.0, 18.0, 0.08), m["asphalt"])
    zj.box((15.5, 0.0, 0.075), (15.0, 20.0, 0.15), m["verge_grass"])
    zj.box((8.1, 0.0, 0.08), (0.24, 20.0, 0.16), m["curb_granite"])

    # Slight 4-deg oblique pipe & wall run across the 36-deg telephoto frame (receding left -> right!)
    rack = zj.child((12.8, 0.0, 0.0), radians(-4.0))
    tones = m["mid_pipe_tones"]
    # 3 mottled rusted lower/mid pipes + shiny galvanized top tracer pipe (`ART_02_closeup` signature!)
    _build_jacketed_pipe(rack, 0.0, -8.5, 0.0, 8.5, 1.38, 0.30, 1.35, tones[::-1], m["rust_deep"], m["flange_dark"], segs=20, strap_bands=False)
    _build_jacketed_pipe(rack, -0.04, -8.5, -0.04, 8.5, 2.24, 0.18, 1.40, tones, m["rust_oxide"], m["flange_dark"], segs=18, strap_bands=False)
    _build_jacketed_pipe(rack, 0.02, -8.5, 0.02, 8.5, 3.04, 0.26, 1.45, tones, m["rust_deep"], m["flange_dark"], segs=20, strap_bands=False)
    rack.cylinder((-0.14, -8.5, 4.62), (-0.14, 8.5, 4.62), 0.072, m["galv_shiny"], 14)
    for gv in (-5.0, -1.5, 2.0, 5.5):
        rack.cylinder((-0.14, gv - 0.03, 4.62), (-0.14, gv + 0.03, 4.62), 0.095, m["flange_dark"], 14)

    # Foreground left & right heavy brown rusted H-beam steel columns framing `ART_02_closeup`!
    for cu, cv, cw in ((9.2, 2.35, 0.24), (7.8, -2.28, 0.28), (11.6, 1.55, 0.20)):
        zj.box((cu, cv, 2.95), (cw, cw, 5.70), m["rust_oxide"])
        zj.box((cu, cv, 0.22), (cw + 0.12, cw + 0.12, 0.16), m["conc_coping"])

    # Hero center slender pale-grey 4-angle X-lattice steel truss column (`u = 11.45, v = +0.12`)
    # Occludes the middle steel window behind it (`由格构遮挡钢窗的反转核对管距`)!
    tu, tv = 11.45, 0.12
    zj.box((tu - 0.15, tv + 0.08, 0.48), (0.16, 0.16, 0.66), m["rust_ochre"])
    for su in (-0.11, 0.11):
        for sv in (-0.11, 0.11):
            zj.box((tu + su, tv + sv, 2.95), (0.036, 0.036, 5.60), m["pale_truss"])
    z_c = 0.20
    while z_c + 0.36 <= 5.45:
        zn = z_c + 0.36
        zj.beam((tu - 0.11, tv - 0.11, z_c), (tu - 0.11, tv + 0.11, zn), 0.020, 0.014, m["pale_truss"])
        zj.beam((tu - 0.11, tv + 0.11, z_c), (tu - 0.11, tv - 0.11, zn), 0.020, 0.014, m["pale_truss"])
        zj.beam((tu - 0.11, tv - 0.11, z_c), (tu + 0.11, tv - 0.11, zn), 0.020, 0.014, m["pale_truss"])
        zj.beam((tu + 0.11, tv - 0.11, z_c), (tu - 0.11, tv - 0.11, zn), 0.020, 0.014, m["pale_truss"])
        z_c = zn
    # Pale-grey cantilevered top box bracket (`Z = 4.92..5.14`, `ART_02_closeup` upper-center!)
    zj.box((tu - 0.16, tv, 5.04), (0.44, 0.34, 0.22), m["pale_truss"])

    # Secondary dark steel X-laced rear support post behind the pipes (`u = 13.55, v = -0.58`)
    ru, rv = 13.55, -0.58
    for su in (-0.11, 0.11):
        for sv in (-0.11, 0.11):
            zj.box((ru + su, rv + sv, 3.05), (0.038, 0.038, 5.80), m["dark_truss"])
    z_r = 0.25
    while z_r + 0.42 <= 5.60:
        zn = z_r + 0.42
        zj.beam((ru - 0.11, rv - 0.11, z_r), (ru - 0.11, rv + 0.11, zn), 0.022, 0.016, m["dark_truss"])
        zj.beam((ru - 0.11, rv + 0.11, z_r), (ru - 0.11, rv - 0.11, zn), 0.022, 0.016, m["dark_truss"])
        z_r = zn
    zj.beam((tu, tv, 4.95), (ru, rv, 4.65), 0.09, 0.12, m["rust_deep"])


def build_street(ir, root) -> None:
    rng = Random(75101)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"A751_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltBase", "#585856", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#4c4c4a", rough=0.80, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#67645e", rough=0.88, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#444546", rough=0.68, kind="asphalt")
    tar_seam = mat("TarSeam", "#2a2927", rough=0.52)
    gutter_conc = mat("GutterConc", "#7d7a74", rough=0.83)
    subgrade = mat("Subgrade", "#433f3b", rough=0.92)
    lot_apron = mat("LotApron", "#706d68", rough=0.86)
    verge_grass = mat("VergeGrass", "#3c4b2d", rough=0.88)

    curb_granite = mat("CurbGranite", "#88847d", rough=0.76)
    curb_granite_alt = mat("CurbGraniteAlt", "#7c7871", rough=0.79)
    conc_coping = mat("ConcCoping", "#938f87", rough=0.78)
    grey_bricks = [
        mat("GreyBrick0", "#696864", rough=0.86),
        mat("GreyBrick1", "#5d5c58", rough=0.88),
        mat("GreyBrick2", "#75736e", rough=0.84),
        mat("GreyBrick3", "#52514e", rough=0.89),
    ]
    plaza_pavers = [
        mat("PlazaPaver0", "#8e8880", rough=0.81),
        mat("PlazaPaver1", "#827c75", rough=0.83),
        mat("PlazaPaver2", "#968a80", rough=0.80),
        mat("PlazaPaver3", "#79746e", rough=0.84),
    ]
    tactile_yellow = mat("TactileStrip", "#d2a034", rough=0.64, kind="paint")

    rust_deep = mat("RustDeep", "#54362a", rough=0.72, metal=0.40, kind="metal")
    rust_ochre = mat("RustOchre", "#8e5634", rough=0.75, metal=0.32, kind="metal")
    rust_bright = mat("RustBrightOchre", "#9e6238", rough=0.78, metal=0.26, kind="metal")
    peeled_primer = mat("PeeledGreyPrimer", "#858b7e", rough=0.74, metal=0.22, kind="paint")
    rust_oxide = mat("RustOxide", "#6b412e", rough=0.70, metal=0.38, kind="metal")
    stair_red_steel = mat("StairRedSteel", "#764638", rough=0.66, metal=0.42, kind="metal")
    pale_truss = mat("PaleGreyTruss", "#b3b6ae", rough=0.60, metal=0.32, kind="metal")
    dark_truss = mat("DarkChannelTruss", "#3c3936", rough=0.64, metal=0.46, kind="metal")
    galv_shiny = mat("GalvTracerPipe", "#bcc2c6", rough=0.28, metal=0.80, kind="metal")
    companion_grey = mat("CompanionGreyPipe", "#9ca1a4", rough=0.42, metal=0.52, kind="metal")
    silver_rack = mat("SilverTubular", "#aeb4b8", rough=0.36, metal=0.68, kind="metal")
    white_rail = mat("WhiteLowRail", "#e1e3e5", rough=0.36, metal=0.18, kind="paint")

    pipe_jackets = [
        mat("SteamJacket0", "#5a4d44", rough=0.71, metal=0.25, kind="metal"),
        mat("SteamJacket1", "#53473f", rough=0.73, metal=0.23, kind="metal"),
        mat("SteamJacket2", "#615146", rough=0.70, metal=0.26, kind="metal"),
        mat("SteamJacket3", "#4e443d", rough=0.74, metal=0.22, kind="metal"),
    ]
    pipe_seam_soft = mat("SteamSeamBand", "#463c35", rough=0.68, metal=0.34, kind="metal")
    mid_pipe_tones = [
        mat("MidPipeOlive", "#574e42", rough=0.74, metal=0.26, kind="metal"),
        mat("MidPipeUmber", "#51463b", rough=0.75, metal=0.28, kind="metal"),
        mat("MidPipeRust", "#634836", rough=0.76, metal=0.30, kind="metal"),
        mat("MidPipeSoot", "#484037", rough=0.78, metal=0.25, kind="metal"),
    ]
    flange_dark = mat("FlangeDark", "#35312e", rough=0.58, metal=0.54, kind="metal")
    cast_iron = mat("CastIron", "#46423f", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f20", rough=0.90)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m_id: int) -> None:
        xa = max(_LX_MIN, min(x0, x1))
        xb = min(_LX_MAX, max(x0, x1))
        ya = max(_LY_MIN, min(y0, y1))
        yb = min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m_id)

    # =========================================================================
    # 1. SUB-GRADE & 751 NORTH ROAD ASPHALT CARRIAGEWAY (`Z = 0.00 m`)
    # =========================================================================
    box_xy(-136.0, 224.0, -34.0, 108.0, -0.32, -0.006, subgrade)
    box_xy(5.0, 224.0, -108.0, -34.0, -0.32, -0.006, subgrade)
    box_xy(-136.0, -45.0, -108.0, -34.0, -0.32, -0.006, subgrade)

    box_xy(-135.0, 222.0, 8.8, 106.0, -0.005, 0.140, lot_apron)
    box_xy(6.0, 222.0, -106.0, -12.0, -0.005, 0.140, lot_apron)
    box_xy(-135.0, -46.0, -106.0, -12.0, -0.005, 0.140, lot_apron)
    box_xy(155.0, 222.0, -12.0, 8.8, -0.005, 0.140, lot_apron)

    # Main 6.8 m E-W carriageway: ly in [-3.40, +3.40], lx in [-136.0, +160.0] (open to West for C02-F!)
    box_xy(-136.0, 160.0, -3.40, 3.40, -0.05, 0.0, asphalt)
    box_xy(9.70, 29.50, -5.40, -3.40, -0.04, 0.018, asphalt_dust)
    box_xy(29.50, 38.00, -12.00, -3.40, -0.04, 0.015, asphalt)
    box_xy(118.0, 124.0, -28.0, 32.0, -0.04, 0.0, asphalt_patch)

    box_xy(-120.0, 124.0, 3.14, 3.40, 0.0, 0.0014, gutter_conc)
    box_xy(-120.0, 9.80, -3.40, -3.14, 0.0, 0.0014, gutter_conc)
    box_xy(11.40, 29.50, -5.40, -5.14, 0.018, 0.0195, gutter_conc)
    box_xy(38.00, 124.0, -3.40, -3.14, 0.0, 0.0014, gutter_conc)

    # Shared `beijing_assets.road` worn wheel tracks, bitumen crack seals & cast-iron manhole covers
    worn_tracks(root, -95.0, 120.0, (-1.65, 1.55), asphalt_wear, seed=75101)
    crack_seals(
        root,
        (
            (2.4, -1.8, 13.5, -1.3),
            (5.5, 1.2, 18.0, 0.8),
            (7.8, -2.5, 8.6, 2.2),
            (16.0, 0.3, 32.0, 0.7),
            (34.0, 1.5, 52.0, 1.1),
        ),
        tar_seam,
        seed=75102,
    )
    for mx, my in ((10.55, -2.82), (25.4, 1.35), (49.0, -1.45), (78.0, 0.95), (-9.5, 0.6)):
        iron_cover(root, mx, my, cast_iron, flange_dark)

    for sx in (-14.0, 2.2, 15.1, 28.2, 44.5, 68.0, 94.0):
        zb = 0.018 if 12.0 <= sx <= 29.0 else 0.0
        sy = -3.52 if 12.0 <= sx <= 29.0 else -3.24
        box_xy(sx - 0.36, sx + 0.36, sy - 0.16, sy + 0.16, zb, zb + 0.006, drain_pit)
        for k in range(7):
            bx = sx - 0.27 + k * 0.09
            box_xy(bx - 0.013, bx + 0.013, sy - 0.14, sy + 0.14, zb + 0.006, zb + 0.010, cast_iron)

    # =========================================================================
    # 2. SOUTH PLAZA (`Z = 0.16 m`), ROUNDED CURB CORNER, BIKE RACK & ARCHED RAIL
    # =========================================================================
    box_xy(-45.0, 9.85, -12.00, -3.40, -0.02, 0.155, subgrade)
    box_xy(9.85, 11.50, -12.00, -5.05, -0.02, 0.155, subgrade)
    rc_cx, rc_cy, rc_r = 9.85, -5.05, 1.65
    n_arc = 10
    for i in range(n_arc):
        a0 = 0.5 * pi * (i / n_arc)
        a1 = 0.5 * pi * ((i + 1) / n_arc)
        xi0, yi0 = rc_cx + sin(a0) * (rc_r - 0.26), rc_cy + cos(a0) * (rc_r - 0.26)
        xi1, yi1 = rc_cx + sin(a1) * (rc_r - 0.26), rc_cy + cos(a1) * (rc_r - 0.26)
        xo0, yo0 = rc_cx + sin(a0) * rc_r, rc_cy + cos(a0) * rc_r
        xo1, yo1 = rc_cx + sin(a1) * rc_r, rc_cy + cos(a1) * rc_r
        root.mesh(
            [(rc_cx, rc_cy, 0.0), (xi1, yi1, 0.0), (xi0, yi0, 0.0),
             (rc_cx, rc_cy, 0.160), (xi1, yi1, 0.160), (xi0, yi0, 0.160)],
            [(3, 4, 5), (0, 2, 1), (1, 2, 5, 4)],
            plaza_pavers[i % 4],
        )
        root.mesh(
            [(xi0, yi0, 0.0), (xo0, yo0, 0.0), (xo1, yo1, 0.0), (xi1, yi1, 0.0),
             (xi0, yi0, 0.163), (xo0, yo0, 0.163), (xo1, yo1, 0.163), (xi1, yi1, 0.163)],
            [(4, 7, 6, 5), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            curb_granite if i % 2 == 0 else curb_granite_alt,
        )

    box_xy(-45.0, 9.85, -3.66, -3.40, -0.01, 0.163, curb_granite)
    box_xy(11.24, 11.50, -5.40, -5.05, -0.01, 0.163, curb_granite)
    box_xy(11.50, 29.50, -5.64, -5.40, 0.015, 0.163, curb_granite_alt)
    box_xy(38.00, 155.0, -3.66, -3.40, -0.01, 0.163, curb_granite)

    # Clean modular stone/brick south promenade paving (`Z = 0.160 m`) + low grey-brick corner plinth (`C02-R` right!)
    box_xy(-45.0, 9.84, -12.00, -3.66, 0.153, 0.160, plaza_pavers[0])
    box_xy(9.84, 11.24, -12.00, -5.05, 0.153, 0.160, plaza_pavers[1])
    box_xy(11.50, 29.50, -12.00, -5.64, 0.153, 0.160, plaza_pavers[2])
    box_xy(38.00, 155.0, -12.00, -3.66, 0.153, 0.160, plaza_pavers[0])
    for kx in range(-16, 10, 2):
        box_xy(kx + 0.04, kx + 1.96, -10.8, -3.68, 0.158, 0.161, plaza_pavers[abs(kx) % 4])
    # Low grey-brick planter plinth on far-west south plaza (`lx in [-13.5, -8.5]`, `C02-R` bottom-right!)
    box_xy(-11.0, -5.2, 0.16, 0.62, -7.2, -5.2, grey_bricks[1]) if False else None
    box_xy(-13.5, -8.5, -7.4, -5.1, 0.16, 0.62, grey_bricks[1])
    box_xy(-13.6, -8.4, -7.5, -5.0, 0.62, 0.67, conc_coping)

    # Unbroken yellow tactile strip along south walk
    box_xy(-44.0, 9.20, -5.02, -4.68, 0.158, 0.164, tactile_yellow)
    box_xy(9.02, 9.38, -6.32, -4.68, 0.158, 0.164, tactile_yellow)
    box_xy(9.02, 29.35, -6.32, -5.98, 0.158, 0.164, tactile_yellow)
    box_xy(38.20, 154.0, -5.02, -4.68, 0.158, 0.164, tactile_yellow)

    # Low silver tubular bike rack in south recess (`lx in [16.5, 27.5], ly = -3.65`)
    rack_y = -3.65
    root.cylinder((16.50, rack_y - 0.11, 0.10), (27.50, rack_y - 0.11, 0.10), 0.018, silver_rack, 8)
    root.cylinder((16.50, rack_y + 0.11, 0.10), (27.50, rack_y + 0.11, 0.10), 0.018, silver_rack, 8)
    root.cylinder((16.50, rack_y, 0.50), (27.50, rack_y, 0.50), 0.020, silver_rack, 8)
    for x_loop in [16.8 + 0.42 * k for k in range(25)]:
        root.cylinder((x_loop, rack_y - 0.11, 0.10), (x_loop, rack_y, 0.50), 0.012, silver_rack, 6)
        root.cylinder((x_loop, rack_y + 0.11, 0.10), (x_loop, rack_y, 0.50), 0.012, silver_rack, 6)

    # East-south low white U-arch curb guardrail (`lx in [39.5, 82.0], ly = -3.56`, `C02-F` foreground-left!)
    for bx_i in range(17):
        px = 39.5 + bx_i * 2.5
        root.box((px, -3.56, 0.185), (0.12, 0.18, 0.05), cast_iron)
        root.box((px, -3.56, 0.41), (0.05, 0.05, 0.44), white_rail)
        if bx_i < 16:
            nx_p = px + 2.5
            root.cylinder((px, -3.56, 0.23), (nx_p, -3.56, 0.23), 0.015, white_rail, 6)
            for h_i in range(6):
                hx = px + 0.30 + h_i * 0.38
                root.cylinder((hx - 0.11, -3.56, 0.23), (hx - 0.11, -3.56, 0.52), 0.013, white_rail, 6)
                root.cylinder((hx + 0.11, -3.56, 0.23), (hx + 0.11, -3.56, 0.52), 0.013, white_rail, 6)
                root.cylinder((hx - 0.11, -3.56, 0.52), (hx, -3.56, 0.61), 0.013, white_rail, 6)
                root.cylinder((hx, -3.56, 0.61), (hx + 0.11, -3.56, 0.52), 0.013, white_rail, 6)

    # =========================================================================
    # 3. NORTH CURB, MULTI-STEP GREY-BRICK PLATFORM (`C02-D`), STAIR & APRONS
    # =========================================================================
    # North sidewalk granite curb (`ly in [3.40, 3.64]`, lowered across vehicle forecourt `lx in [16.2, 27.2]`)
    box_xy(-120.0, 16.2, 3.40, 3.64, -0.01, 0.153, curb_granite)
    box_xy(16.2, 27.2, 3.40, 3.64, -0.01, 0.048, curb_granite_alt)
    box_xy(27.2, 118.0, 3.40, 3.64, -0.01, 0.153, curb_granite)
    box_xy(-120.0, 118.0, 3.64, 4.25, -0.01, 0.148, plaza_pavers[1])

    # North clear forecourt apron (`lx in [-25.0, +115.0], ly in [4.25, 8.85]`, winter paved/hardscape on 751 North Rd!)
    box_xy(-25.0, 115.0, 4.25, 8.85, -0.01, 0.150, plaza_pavers[2])
    # Low dark steel wheel-stop rails along north curb (`lx = 16.4..25.2, ly = 3.85`, `ART_01_facade`!)
    for wx0 in (16.4, 19.0, 21.6, 24.2):
        for leg_x in (wx0, wx0 + 1.12):
            root.cylinder((leg_x, 3.85, 0.15), (leg_x, 3.85, 0.34), 0.026, dark_truss, 8)
        root.cylinder((wx0 - 0.04, 3.85, 0.34), (wx0 + 1.16, 3.85, 0.34), 0.028, dark_truss, 8)

    # Stepped grey-brick pier base for Lattice Tower #1 (`lx in [3.80, 5.70], ly in [3.45, 5.35], Z = 0..0.545 m`)
    box_xy(3.80, 5.70, 3.45, 5.35, 0.0, 0.49, grey_bricks[0])
    for rz in (0.14, 0.28, 0.42):
        box_xy(3.78, 5.72, 3.43, 5.37, rz, rz + 0.02, grey_bricks[2])
    box_xy(3.75, 5.75, 3.42, 5.38, 0.49, 0.545, conc_coping)

    # Multi-step grey-brick raised loading platform (`多级青砖台基`, `lx in [3.40, 15.35], ly in [4.15, 5.96], Z = 0..0.72 m`)
    # Leaves the rear `ly in [6.02, 8.80]` factory forecourt lane at `Z = 0.15 m` open for parked vehicles (`C02-D`!)
    box_xy(3.40, 15.35, 4.15, 5.96, 0.0, 0.67, grey_bricks[1])
    for rz in (0.18, 0.36, 0.54):
        box_xy(3.38, 15.37, 4.13, 5.98, rz, rz + 0.024, grey_bricks[2])
    box_xy(3.36, 15.42, 4.10, 6.00, 0.67, 0.722, conc_coping)
    box_xy(3.42, 15.30, 4.22, 5.90, 0.68, 0.724, plaza_pavers[3])
    # 3 stepped grey-brick risers wrapping the East & SE platform end (`lx = 15.35..16.25`, `C02-D` bottom-right!)
    for s_idx, (xe, ys_s, zt) in enumerate(((15.65, 3.98, 0.53), (15.95, 3.82, 0.34), (16.25, 3.68, 0.19))):
        box_xy(13.20, xe, ys_s, 5.96, 0.14, zt - 0.03, grey_bricks[s_idx % 3])
        box_xy(13.18, xe + 0.03, ys_s - 0.02, 5.98, zt - 0.03, zt, conc_coping)

    # Industrial cast-iron rail wheelset axle artifact displayed on the grey-brick platform (`lx = 12.65, ly = 5.35`, `C02-D`!)
    root.cylinder((11.85, 5.35, 0.94), (13.55, 5.35, 0.94), 0.048, rust_deep, 10)
    for wx_a in (12.02, 13.38):
        root.cylinder((wx_a - 0.04, 5.35, 0.94), (wx_a + 0.04, 5.35, 0.94), 0.24, rust_oxide, 16)
        root.box((wx_a, 5.35, 0.76), (0.12, 0.38, 0.08), flange_dark)

    # Rusted steel industrial staircase climbing East -> West (`lx = 11.45 -> 5.75, Z = 0.72 -> 3.08 m`)
    st_x_bot, st_x_top = 11.45, 5.75
    st_z_bot, st_z_top = 0.72, 3.08
    st_y0, st_y1 = 4.66, 5.82
    for sy in (st_y0, st_y1):
        root.beam((st_x_bot, sy, st_z_bot + 0.08), (st_x_top, sy, st_z_top - 0.06), 0.08, 0.24, stair_red_steel)
    for s_i in range(13):
        t = (s_i + 0.5) / 13.0
        tx = st_x_bot + (st_x_top - st_x_bot) * t
        tz = st_z_bot + (st_z_top - st_z_bot) * t
        box_xy(tx - 0.20, tx + 0.20, st_y0 + 0.04, st_y1 - 0.04, tz - 0.035, tz, rust_deep)
    box_xy(3.75, 5.80, st_y0 - 0.04, st_y1 + 0.04, 2.98, 3.08, stair_red_steel)
    # Upper landing perforated safety side-screens (`C02-D` upper-left!) & 3-rail handrails
    box_xy(4.10, 5.70, st_y0 - 0.04, st_y0 + 0.02, 3.08, 4.06, stair_red_steel)
    for sy in (st_y0, st_y1):
        for p_k in range(5):
            pt = p_k / 4.0
            px = st_x_bot + (st_x_top - st_x_bot) * pt
            pz = st_z_bot + (st_z_top - st_z_bot) * pt
            root.cylinder((px, sy, pz), (px, sy, pz + 0.98), 0.020, rust_deep, 8)
        for h_off in (0.34, 0.66, 0.98):
            root.cylinder((st_x_bot, sy, st_z_bot + h_off), (st_x_top, sy, st_z_top + h_off), 0.018, rust_deep, 8)
            root.cylinder((st_x_top, sy, st_z_top + h_off), (3.80, sy, st_z_top + h_off), 0.018, rust_deep, 8)

    # =========================================================================
    # 4. WEST ELEVATED CATWALK (`C02-R` LEFT) & TRANSVERSE ROAD PIPE BRIDGE (`C02-F` WEST!)
    # =========================================================================
    # West-north elevated steel catwalk platform (`lx in [-11.5, +3.75], ly in [3.65, 8.65], Z = 3.92 m`, `C02-R` left!)
    box_xy(-11.5, 3.75, 3.68, 8.65, 3.82, 3.98, stair_red_steel)
    box_xy(-11.5, 3.75, 3.66, 3.74, 3.98, 4.92, stair_red_steel)
    for cx_p in (-10.8, -5.8, -0.8, 3.55):
        for cy_p in (3.82, 8.35):
            if cx_p < 3.0 or cy_p > 6.0:
                box_xy(cx_p - 0.35, cx_p + 0.35, cy_p - 0.35, cy_p + 0.35, 0.14, 0.52, grey_bricks[1])
                box_xy(cx_p - 0.12, cx_p + 0.12, cy_p - 0.12, cy_p + 0.12, 0.52, 3.84, rust_oxide)
    # Flights connecting upper catwalk `Z = 3.98` down to stair landing `Z = 3.08`
    root.beam((-0.6, 4.68, 3.96), (3.75, 4.68, 3.06), 0.10, 0.22, stair_red_steel)

    # Transverse Overhead Steel Pipe Bridge spanning across 751 North Rd at `lx = -18.5 m` (`Z_soffit = 5.38 m`, `C02-F`!)
    for py_b in (-6.2, -3.75, 3.75, 7.2):
        box_xy(-19.6, -17.4, py_b - 0.16, py_b + 0.16, 0.15, 6.25, rust_deep)
    box_xy(-19.8, -17.2, -10.8, 8.8, 5.38, 5.62, rust_oxide)
    box_xy(-19.8, -17.2, -10.8, 8.8, 6.20, 6.38, rust_deep)
    for vy_tr in range(-10, 8, 2):
        root.beam((-17.3, vy_tr, 5.48), (-17.3, vy_tr + 2.0, 6.28), 0.08, 0.08, rust_ochre)
        root.beam((-17.3, vy_tr + 2.0, 5.48), (-17.3, vy_tr, 6.28), 0.08, 0.08, rust_ochre)
    root.cylinder((-18.2, -11.5, 5.90), (-18.2, 9.2, 5.90), 0.28, pipe_jackets[1], 16)
    root.cylinder((-18.9, -11.5, 5.95), (-18.9, 9.2, 5.95), 0.19, mid_pipe_tones[2], 14)

    # =========================================================================
    # 5. GIANT OVERHEAD STEAM PIPELINE (`Z = 7.55 m, ly = +4.05 m`), COMPANION PIPE,
    #    4-LEG X-LATTICE TOWERS (`lx = 4.75, 28.5, 52.5, 76.5, 102.0`) & SADDLES (`鞍座`)
    # =========================================================================
    big_y, big_z, big_r = 4.05, 7.55, 0.49

    # 90-deg mitered emergence from North factory wall (`lx = -1.8, ly = 8.9 -> ly = 4.05`, `C02-R` upper-left!)
    _build_jacketed_pipe(root, -1.8, 8.95, -1.8, 4.95, big_z, big_r * 0.96, 1.3, pipe_jackets, pipe_seam_soft, flange_dark, segs=22)
    root.cylinder((-1.8, 4.95, big_z), (-0.4, 4.05, big_z), big_r * 0.98, pipe_jackets[2], 22)
    # Along-street main run `lx = -0.4 .. +84.0`, U-expansion loop `84..92`, and continuation `92..118`
    _build_jacketed_pipe(root, -0.4, big_y, 84.0, big_y, big_z, big_r, 1.75, pipe_jackets, pipe_seam_soft, flange_dark, segs=24)
    loop_y = 6.85
    _build_jacketed_pipe(root, 84.0, big_y - 0.15, 84.0, loop_y + 0.15, big_z, big_r * 0.95, 1.4, pipe_jackets, pipe_seam_soft, flange_dark)
    _build_jacketed_pipe(root, 83.85, loop_y, 92.15, loop_y, big_z, big_r, 1.6, pipe_jackets, pipe_seam_soft, flange_dark)
    _build_jacketed_pipe(root, 92.0, loop_y + 0.15, 92.0, big_y - 0.15, big_z, big_r * 0.95, 1.4, pipe_jackets, pipe_seam_soft, flange_dark)
    _build_jacketed_pipe(root, 92.0, big_y, 118.0, big_y, big_z, big_r, 1.75, pipe_jackets, pipe_seam_soft, flange_dark, segs=22)

    # Piggybacked silver-grey companion steam tracer pipe riding along upper-north shoulder (`C02-D` & `C02-F`!)
    root.cylinder((-1.5, 8.95, big_z + 0.52), (-1.5, 4.38, big_z + 0.52), 0.135, companion_grey, 14)
    root.cylinder((-1.5, 4.38, big_z + 0.52), (84.0, 4.38, big_z + 0.52), 0.135, companion_grey, 14)

    # 5 Heavy 4-Leg X-Braced Rusted Steel Lattice Trestle Towers + Curved Pipe Saddle Cradles (`管底鞍座`)
    tower_stations = (4.75, 28.5, 52.5, 76.5, 102.0)
    rust_cycle = (rust_ochre, rust_oxide, rust_deep)
    for t_idx, tx in enumerate(tower_stations):
        ty = 4.18 if t_idx == 0 else big_y
        if t_idx == 0:
            z_base = 0.545  # lands on stepped grey-brick pier base #1
        else:
            # Stepped grey-brick pedestal set back north of `ly = +3.40` curb (`ly in [3.44, 4.74]`)
            box_xy(tx - 0.66, tx + 0.66, 3.44, 4.74, 0.0, 0.39, grey_bricks[t_idx % 3])
            box_xy(tx - 0.70, tx + 0.70, 3.42, 4.76, 0.39, 0.45, conc_coping)
            z_base = 0.45

        z_cap = big_z - big_r - 0.04
        dx_lo, dy_lo = 0.52, 0.52
        dx_hi, dy_hi = 0.42, 0.46

        def leg_pos(sx: int, sy: int, frac: float) -> tuple[float, float, float]:
            hx = dx_lo + (dx_hi - dx_lo) * frac
            hy = dy_lo + (dy_hi - dy_lo) * frac
            return (tx + sx * hx, ty + sy * hy, z_base + (z_cap - z_base) * frac)

        n_panels = 6
        for sx in (-1, 1):
            for sy in (-1, 1):
                p_bot = leg_pos(sx, sy, 0.0)
                root.box((p_bot[0], p_bot[1], z_base + 0.04), (0.22, 0.22, 0.08), flange_dark)
                for pk in range(n_panels):
                    pa = leg_pos(sx, sy, pk / n_panels)
                    pb = leg_pos(sx, sy, (pk + 1) / n_panels)
                    root.beam(pa, pb, 0.135, 0.135, rust_cycle[(pk + sx + sy + t_idx) % 3])
                    if t_idx == 0 and pk < 4 and (pk + sx) % 2 == 0:
                        pm = peeled_primer if sy < 0 else rust_bright
                        root.beam(pa, pb, 0.138, 0.138, pm)

        for pk in range(n_panels):
            f0, f1 = pk / n_panels, (pk + 1) / n_panels
            c00_a, c10_a, c11_a, c01_a = leg_pos(-1, -1, f0), leg_pos(1, -1, f0), leg_pos(1, 1, f0), leg_pos(-1, 1, f0)
            c00_b, c10_b, c11_b, c01_b = leg_pos(-1, -1, f1), leg_pos(1, -1, f1), leg_pos(1, 1, f1), leg_pos(-1, 1, f1)
            for qa, qb in ((c00_b, c10_b), (c10_b, c11_b), (c11_b, c01_b), (c01_b, c00_b)):
                root.beam(qa, qb, 0.066, 0.066, rust_deep)
            for a0, b0, a1, b1 in (
                (c00_a, c10_a, c00_b, c10_b),
                (c11_a, c01_a, c11_b, c01_b),
                (c10_a, c11_a, c10_b, c11_b),
                (c01_a, c00_a, c01_b, c00_b),
            ):
                root.beam(a0, b1, 0.050, 0.046, rust_ochre)
                root.beam(b0, a1, 0.050, 0.046, rust_oxide)

        box_xy(tx - 0.56, tx + 0.56, big_y - 0.68, big_y + 0.68, z_cap - 0.08, z_cap + 0.05, rust_deep)
        _pipe_saddle(root, tx, big_y, big_z, big_r, 0.72, flange_dark)

    # =========================================================================
    # 6. SECONDARY NORTH PIPE RACK (`ly = +4.95 m`) WITH CYLINDRICAL STEEL COLUMNS
    #    ON STEPPED GREY-BRICK PLATFORM (`lx = 14.45`, `C02-D` RIGHT-CENTER!)
    # =========================================================================
    sec_y = 4.95
    # Mid-level insulated steam pipe (`Z = 4.10 m, r = 0.23 m`, clears white portal & parked van with 3.87 m headroom!)
    _build_jacketed_pipe(root, 4.2, sec_y, 41.2, sec_y, 4.10, 0.23, 1.55, mid_pipe_tones, pipe_seam_soft, flange_dark, segs=18)
    # Upper twin tracer pipes (`Z = 4.84 m`, `C02-D` upper crosshead!)
    root.cylinder((4.2, sec_y - 0.14, 4.84), (41.2, sec_y - 0.14, 4.84), 0.085, companion_grey, 12)
    root.cylinder((4.2, sec_y + 0.14, 4.84), (41.2, sec_y + 0.14, 4.84), 0.075, galv_shiny, 12)
    # Vertical exhaust stack riser above east 1F red-brick annex roof (`lx = 36.2, ly = 4.55`, `C02-F` upper-right!)
    root.cylinder((36.2, 4.55, 3.65), (36.2, 4.55, 5.25), 0.24, flange_dark, 14)
    root.cylinder((36.2, 4.55, 5.22), (36.2, 4.55, 5.42), 0.31, flange_dark, 14)

    # Cylindrical rusted tubular steel support columns (`右圆钢柱落于青砖台基`, `lx = 8.4, 14.45, 21.8, 27.6`)
    # Note: `lx = 14.45` lands directly on the east corner of the stepped grey-brick platform (`C02-D`!),
    # and `lx = 21.8` stands cleanly between the `lx = 19.6` white portal and `lx = 24.4` right bay!
    for cx_col in (8.40, 14.45, 21.80, 27.60):
        z_foot = 0.722 if cx_col < 15.3 else 0.28
        if cx_col >= 15.3:
            box_xy(cx_col - 0.26, cx_col + 0.26, sec_y - 0.26, sec_y + 0.26, 0.14, 0.28, grey_bricks[1])
        root.cylinder((cx_col, sec_y, z_foot), (cx_col, sec_y, z_foot + 0.05), 0.20, flange_dark, 14)
        root.cylinder((cx_col, sec_y, z_foot + 0.05), (cx_col, sec_y, 4.74), 0.125, rust_ochre, 14)
        # T-crosshead beam & curved pipe saddles at Z = 4.10 m and Z = 4.84 m
        box_xy(cx_col - 0.11, cx_col + 0.11, sec_y - 0.42, sec_y + 0.42, 3.74, 3.84, rust_deep)
        _pipe_saddle(root, cx_col, sec_y, 4.10, 0.23, 0.24, flange_dark)
        box_xy(cx_col - 0.10, cx_col + 0.10, sec_y - 0.36, sec_y + 0.36, 4.68, 4.76, rust_deep)

    # Continuing east multi-layer pipe rack east of the 1F red-brick annex (`lx = 41.2 .. 104.0, ly = 5.65`)
    _build_jacketed_pipe(root, 41.2, 5.65, 104.0, 5.65, 4.22, 0.23, 1.55, mid_pipe_tones, pipe_seam_soft, flange_dark)
    _build_jacketed_pipe(root, 46.4, 5.65, 96.0, 5.65, 3.35, 0.19, 1.50, mid_pipe_tones[::-1], pipe_seam_soft, flange_dark)
    for hx_e in (47.0, 59.5, 72.0, 85.0, 98.0):
        for fy_e in (5.15, 6.15):
            box_xy(hx_e - 0.09, hx_e + 0.09, fy_e - 0.09, fy_e + 0.09, 0.15, 4.85, rust_deep)
        for tz_e in (3.10, 3.94, 4.75):
            box_xy(hx_e - 0.08, hx_e + 0.08, 5.08, 6.22, tz_e - 0.05, tz_e + 0.02, rust_deep)

    # =========================================================================
    # 7. ISOLATED 751 MIDDLE STREET (`751中街`) VIGNETTE FOR `Ref_ART_02_closeup`
    # =========================================================================
    _build_middle_street_closeup_pipes(root, dict(
        subgrade=subgrade,
        asphalt=asphalt,
        verge_grass=verge_grass,
        curb_granite=curb_granite,
        conc_coping=conc_coping,
        mid_pipe_tones=mid_pipe_tones,
        rust_deep=rust_deep,
        rust_oxide=rust_oxide,
        rust_ochre=rust_ochre,
        flange_dark=flange_dark,
        galv_shiny=galv_shiny,
        pale_truss=pale_truss,
        dark_truss=dark_truss,
    ))
