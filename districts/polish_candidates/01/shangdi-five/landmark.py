"""BJ13 H02 `shangdi-five`: 6th St Glass Corner Landmarks (`弘源首著大厦`, `研华科技大厦`, `自主创新大厦`) & 5th-to-6th St Campus Walls.

BJ13 Upgrades (`BD_010 H02-LJ` & `BD_008 H02-TC`, `docs/parallel/BJ13-work.md` #2):
  1. Articulates North-Side Glass Corner Buildings (`北侧玻璃转角楼`, `BD_010 H02-LJ-F/R`):
     - **NW Corner `弘源首著大厦` (`w910718286`)**: 8F white architectural portal frame + east corner signage pier
       (`弘源首著大厦` + open parapet slots) wrapping a large recessed sky-blue/silver reflective glass curtain-wall
       facade (`Z = 4.8..27.4 m`) with outward-oriented silver mullions, 1F dark glass colonnade, festive red column
       accents, and projecting entrance canopy facing the open bollard pedestrian plaza.
     - **NE Corner `上地研华科技大厦` (`w910718288`)**: 8F stepped white spandrel block + full-height vertical pale-blue-green
       curtain-wall glass corner tower (`Z = 4.0..29.6 m`) crowned by a white roof portal frame, behind the NE wrought-iron
       campus fence and red-brick pedestrian corner walkway.
     - **SE Corner `自主创新大厦` (`w911133300`)**: 7F warm yellow-ochre & curtain-glass chamfered NW corner R&D building
       (`H02-LJ-R` right background) behind the SE trimmed evergreen hedge.
  2. Connects continuous 5th-to-6th St campus perimeter wrought-iron fences, trimmed evergreen hedges, and vehicle gate
     stations (`步行通道和园区车口逐段衔接`) along both West (`开拓科技园`) and East (`自主创新园西门`) sides of Information Rd.
  3. Preserves 100% of `BD_008 H02-TC` South 4th-St Tech Complex, `BD_007 H02-CX` north green-mesh low wall, `inno`
     tower clearance (`sd4_fixed` `0` bad/hits), and `SHICHUANG_KEEP_OUT` (`0.000 m^2` overlap).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from beijing_assets.storefront import display as shop_display
from street import (
    CHUANGYE_EXT_LINE,
    E_COS,
    INFO_EAST_PTS,
    INFO_WEST_PTS,
    ORIGIN,
    P4_0,
    P5_0,
    P5_1,
    SD4_EXT_LINE,
    SD5_EAST_EXT_LINE,
    W_COS,
    YAW4,
    YAW5,
    YAW5E,
    pt4,
    pt5,
    x_on_polyline_at_y,
)

CORE_CLIP = sbox(-13999.8, 14000.02, -13000.0, 14999.9)

INNO_CENTER = (-13037.5, 14087.5)
INNO_YAW_DEG = 24.0

SHICHUANG_KEEP_OUT = Polygon([
    (-13002.6, 14045.0),
    (-12996.0, 14027.0),
    (-12980.0, 14001.0),
    (-12904.0, 14050.0),
    (-12915.0, 14077.0),
    (-13000.5, 14047.5),
]).buffer(0.8)


def landmark_palette(ir, prefix: str = "SD5_L_") -> dict:
    return {
        "yellow_brick": ir.mat(f"{prefix}YellowBrick", "#c49c72", rough=0.72),
        "ochre_facade": ir.mat(f"{prefix}OchreFacade", "#cfb06a", rough=0.66),
        "tan_band": ir.mat(f"{prefix}TanBand", "#9e7758", rough=0.75),
        "trellis_white": ir.mat(f"{prefix}TrellisWhite", "#e6e7e4", rough=0.42, metal=0.22),
        "portal_white": ir.mat(f"{prefix}PortalWhite", "#eceee9", rough=0.52),
        "win_frame_w": ir.mat(f"{prefix}WinFrameWhite", "#dedfda", rough=0.46),
        "corner_glass": ir.mat(f"{prefix}CornerGlass", "#263b38", kind="facade_glass", rough=0.08, metal=0.16),
        "sky_curtain": ir.mat(f"{prefix}SkyCurtainGlass", "#4e6d84", kind="facade_glass", rough=0.06, metal=0.24),
        "mint_curtain": ir.mat(f"{prefix}MintCurtainGlass", "#496963", kind="facade_glass", rough=0.07, metal=0.20),
        "office_glass": ir.mat(f"{prefix}OfficeGlass", "#2e3f49", kind="facade_glass", rough=0.09, metal=0.15),
        "cyl_glass": ir.mat(f"{prefix}CylCurtainGlass", "#465f73", kind="facade_glass", rough=0.07, metal=0.22),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#374c52", kind="glass", rough=0.08),
        "red_brick": ir.mat(f"{prefix}SouthRedBrick", "#8f4e42", rough=0.76),
        "tech_red_brick": ir.mat(f"{prefix}TechComplexBrick", "#8a483c", rough=0.72),
        "rustic_granite": ir.mat(f"{prefix}RusticGreyGranite", "#aba8a0", rough=0.70),
        "monument_white": ir.mat(f"{prefix}MonumentStoneWhite", "#e7e5de", rough=0.52),
        "hedge_green": ir.mat(f"{prefix}TrimmedHedge", "#2d4226", kind="leaf", rough=0.84),
        "cream_trim": ir.mat(f"{prefix}CreamTrim", "#d8d1c3", rough=0.66),
        "white_wall": ir.mat(f"{prefix}AnnexWhite", "#e3e4df", rough=0.64),
        "alu_silver": ir.mat(f"{prefix}AluSilverPanel", "#bfc5cc", kind="metal", rough=0.38, metal=0.32),
        "dark_band": ir.mat(f"{prefix}AluDarkBand", "#323840", kind="metal", rough=0.42, metal=0.40),
        "green_mesh": ir.mat(f"{prefix}GreenWireMesh", "#2b4d3b", kind="metal", rough=0.48, metal=0.35),
        "green_post": ir.mat(f"{prefix}GreenFencePost", "#234031", kind="metal", rough=0.44, metal=0.42),
        "plinth_stone": ir.mat(f"{prefix}FencePlinth", "#c4bfb5", rough=0.70),
        "teal_roof": ir.mat(f"{prefix}AnnexTealRoof", "#4e7573", kind="metal", rough=0.48, metal=0.28),
        "campus_grey": ir.mat(f"{prefix}CampusGrey", "#94979b", rough=0.70),
        "campus_beige": ir.mat(f"{prefix}CampusBeige", "#b4aa9a", rough=0.70),
        "campus_terra": ir.mat(f"{prefix}CampusTerra", "#a66452", rough=0.72),
        "gate_granite": ir.mat(f"{prefix}GateBlackGranite", "#1d2024", rough=0.38),
        "booth_dark": ir.mat(f"{prefix}BoothDark", "#25282c", kind="metal", rough=0.44, metal=0.35),
        "booth_cabin": ir.mat(f"{prefix}BoothCabinGrey", "#adb2b7", kind="metal", rough=0.44, metal=0.28),
        "booth_plaque": ir.mat(f"{prefix}BoothBronzePlaque", "#6e5d46", kind="metal", rough=0.38, metal=0.58),
        "haohai_stone": ir.mat(f"{prefix}HaohaiLightStone", "#cbc8c0", rough=0.62),
        "haohai_base": ir.mat(f"{prefix}HaohaiDarkGranite", "#35383d", rough=0.52),
        "booth_roof": ir.mat(f"{prefix}BoothRoof", "#b8b4aa", rough=0.62),
        "inox": ir.mat(f"{prefix}InoxGate", "#b6bcc2", kind="metal", rough=0.28, metal=0.78),
        "iron_fence": ir.mat(f"{prefix}IronFence", "#23262a", kind="metal", rough=0.42, metal=0.52),
        "boom_red": ir.mat(f"{prefix}BoomRed", "#c4302a", kind="paint", rough=0.45),
        "cardboard": ir.mat(f"{prefix}ParcelBox", "#a98860", rough=0.82),
        "cone_black": ir.mat(f"{prefix}ConeBlack", "#292b2e", rough=0.76),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#3b3935", rough=0.80),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#eedcb9", rough=0.40, emit=0.50),
        "shelf": ir.mat(f"{prefix}Shelf", "#c8bea8", rough=0.66),
        "tone0": ir.mat(f"{prefix}Tone0", "#26589c", kind="paint", rough=0.45),
        "tone1": ir.mat(f"{prefix}Tone1", "#c24135", kind="paint", rough=0.45),
        "tone2": ir.mat(f"{prefix}Tone2", "#d6a62e", kind="paint", rough=0.45),
        "tone3": ir.mat(f"{prefix}Tone3", "#dfd9cc", rough=0.62),
    }


def _orient_ccw(geom):
    if geom.is_empty:
        return geom
    if isinstance(geom, Polygon):
        return orient(geom, sign=1.0)
    if isinstance(geom, MultiPolygon):
        return MultiPolygon([orient(g, sign=1.0) for g in geom.geoms if not g.is_empty])
    return geom


def _emit_poly(root, poly, z0: float, z1: float, wall_m: int, top_m: int | None = None, clip_box=CORE_CLIP) -> None:
    ox, oy, _ = ORIGIN
    c = _orient_ccw(poly.intersection(clip_box))
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _road_sidewalk_keepout():
    sd5_west = LineString([(-13467.0, 14191.65), (-13333.81, 14252.79), (-13196.17, 14314.82), P5_0]).buffer(8.80, cap_style=2)
    sd5_mid = Polygon([pt5(-6.0, -9.35), pt5(149.0, -9.35), pt5(149.0, 8.95), pt5(-6.0, 8.95)])
    sd6 = LineString([(-13590.8, 14462.1), (-13456.6, 14524.7), (-13315.7, 14585.9), (-13301.5, 14592.7), (-13165.24, 14654.61), (-13024.6, 14714.1)]).buffer(8.80, cap_style=2)
    sd7 = LineString([(-13704.0, 14723.1), (-13435.3, 14843.5), (-13425.5, 14859.5), (-13282.57, 14908.31), (-13152.4, 14947.9)]).buffer(10.80, cap_style=2)
    kaituo = LineString([(-13220.92, 13995.33), (-13333.81, 14252.79), (-13456.6, 14524.7), (-13577.5, 14783.6)]).buffer(8.60, cap_style=2)
    throats = unary_union([
        LineString([(-13122.0, 14195.0), (-13098.0, 14205.5)]).buffer(4.70, cap_style=2),
        LineString([(-13248.0, 14474.0), (-13222.0, 14485.0)]).buffer(4.70, cap_style=2),
        LineString([(-13352.0, 14696.0), (-13325.0, 14708.0)]).buffer(4.70, cap_style=2),
        LineString([(-13168.0, 14232.0), (-13194.0, 14221.0)]).buffer(4.50, cap_style=2),
        LineString([(-13256.0, 14418.0), (-13284.0, 14406.0)]).buffer(4.70, cap_style=2),
        LineString([(-13022.5, 14333.0), (-12994.0, 14345.5)]).buffer(4.50, cap_style=2),
        LineString([(-13098.0, 14500.0), (-13072.0, 14512.0)]).buffer(4.70, cap_style=2),
    ])
    return unary_union([
        LineString(INFO_WEST_PTS).buffer(13.35, cap_style=2),
        LineString(INFO_EAST_PTS).buffer(13.35, cap_style=2),
        SD4_EXT_LINE.buffer(9.20, cap_style=2, join_style=2),
        CHUANGYE_EXT_LINE.buffer(9.50, cap_style=2, join_style=2),
        SD5_EAST_EXT_LINE.buffer(9.20, cap_style=2, join_style=2),
        sd5_west,
        sd5_mid,
        sd6,
        sd7,
        kaituo,
        throats,
    ])


def _secondary_gate_station(root, p: dict, wx: float, wy: float, yaw_deg: float, title: str, throat_half: float = 4.65) -> None:
    ox, oy, _ = ORIGIN
    if not (-13992.0 <= wx <= -13009.0 and 14008.0 <= wy <= 14992.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.14), math.radians(yaw_deg))
    x_booth = -(throat_half + 1.15)
    x_wall = -(throat_half + 3.85)
    x_post = throat_half + 0.45
    sc.box((x_booth, 0.0, 1.15), (1.8, 2.2, 2.30), p["booth_dark"])
    sc.box((x_booth, 0.0, 2.38), (2.3, 2.6, 0.16), p["booth_roof"])
    sc.quad((x_booth - 0.65, -1.12, 0.95), (x_booth + 0.65, -1.12, 0.95),
            (x_booth + 0.65, -1.12, 2.05), (x_booth - 0.65, -1.12, 2.05), p["shop_glass"])
    sc.box((x_wall, -0.35, 0.88), (3.2, 0.46, 1.76), p["gate_granite"])
    sc.box((x_wall, -0.35, 1.80), (3.36, 0.56, 0.08), p["booth_roof"])
    sc.text_3d(title, (x_wall, -0.62, 0.98), 0.28, p["inox"], local_yaw=0.0, max_width=2.9, bold=True, depth=0.02)
    sc.box((x_post, 0.0, 0.62), (0.28, 0.28, 1.24), p["booth_dark"])
    sc.box((x_post, -0.55, 0.88), (0.18, 0.18, 1.65), p["booth_dark"])
    span = (x_post - 0.25) - (x_booth + 1.05)
    n_seg = 6
    seg_w = span / n_seg
    for ks in range(n_seg):
        xc = (x_booth + 1.05) + (ks + 0.5) * seg_w
        sc.box((xc, 0.10, 1.04), (seg_w, 0.06, 0.08), p["boom_red"] if ks % 2 == 0 else p["win_frame_w"])


def _lobby_entrance_canopy(root, p: dict, wx: float, wy: float, yaw_deg: float, width: float = 6.4) -> None:
    ox, oy, _ = ORIGIN
    if not (-13994.0 <= wx <= -13004.5 and 14006.0 <= wy <= 14994.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.14), math.radians(yaw_deg))
    sc.box((0.0, -0.85, 0.05), (width + 1.2, 2.1, 0.10), p["cream_trim"])
    sc.box((0.0, -0.32, 1.72), (width, 0.72, 3.32), p["booth_dark"])
    sc.box((0.0, -0.95, 3.36), (width + 1.1, 2.05, 0.18), p["booth_dark"])
    sc.box((0.0, -0.95, 3.47), (width + 0.9, 1.85, 0.05), p["inox"])
    for dx_p in (-0.5 * width + 0.22, 0.5 * width - 0.22):
        sc.box((dx_p, -1.72, 1.66), (0.18, 0.18, 3.32), p["booth_dark"])
    for dx_g in (-0.26 * width, 0.0, 0.26 * width):
        sc.quad((dx_g - 0.11 * width, -0.70, 0.14), (dx_g + 0.11 * width, -0.70, 0.14),
                (dx_g + 0.11 * width, -0.70, 3.05), (dx_g - 0.11 * width, -0.70, 3.05), p["shop_glass"])
    sc.box((0.0, -0.71, 2.25), (width - 0.5, 0.05, 0.07), p["inox"])
    sc.box((0.0, -0.25, 3.02), (width - 0.8, 0.45, 0.08), p["interior_light"])


def _green_mesh_low_wall_world(root, p: dict, pts: list[tuple[float, float]]) -> None:
    ox, oy, _ = ORIGIN
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 0.8:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.80)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-13998.0 <= px <= -13000.25 and 14002.0 <= py <= 14998.0):
                continue
            sc = root.child((px - ox, py - oy, 0.14), yaw)
            sc.box((0.0, 0.0, 0.86), (0.06, 0.06, 1.72), p["green_post"])
            if bi < nb and (x0 + (bi + 1) / nb * (x1 - x0)) <= -13000.25:
                sc.box((0.5 * bl, 0.0, 0.19), (bl, 0.24, 0.38), p["plinth_stone"])
                sc.box((0.5 * bl, 0.0, 1.68), (bl, 0.04, 0.04), p["green_post"])
                sc.box((0.5 * bl, 0.0, 1.04), (bl, 0.03, 0.03), p["green_post"])
                sc.box((0.5 * bl, 0.0, 0.44), (bl, 0.04, 0.04), p["green_post"])
                n_w = max(5, int(round(bl / 0.24)))
                for kw in range(1, n_w):
                    xw = kw * (bl / n_w)
                    sc.cylinder((xw, 0.0, 0.42), (xw, 0.0, 1.68), 0.011, p["green_mesh"], 5)


def _fence_run_world(root, p: dict, x0: float, y0: float, x1: float, y1: float, gate_t: tuple[float, float] | None = None, gate_title: str | None = None) -> None:
    ox, oy, _ = ORIGIN
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 2.5:
        return
    yaw = math.atan2(dy, dx)
    sc = root.child((x0 - ox, y0 - oy, 0.14), yaw)
    n_bays = max(1, int(round(ln / 4.8)))
    step = ln / n_bays
    for kb in range(n_bays + 1):
        s_here = kb * step
        wx_h = x0 + (s_here / ln) * dx
        if wx_h > -13000.35:
            continue
        in_gate = gate_t is not None and (gate_t[0] + 0.15 < s_here < gate_t[1] - 0.15)
        if not in_gate:
            sc.box((s_here, 0.0, 0.88), (0.44, 0.44, 1.76), p["cream_trim"])
            sc.box((s_here, 0.0, 1.79), (0.52, 0.52, 0.07), p["booth_roof"])
        if kb < n_bays:
            s_mid = s_here + 0.5 * step
            wx_m = x0 + (s_mid / ln) * dx
            if wx_m > -13000.55:
                continue
            if gate_t is not None and not (s_here + step <= gate_t[0] + 0.05 or s_here >= gate_t[1] - 0.05):
                continue
            sc.box((s_mid, 0.0, 0.18), (step - 0.40, 0.24, 0.36), p["cream_trim"])
            sc.box((s_mid, 0.0, 1.50), (step - 0.40, 0.05, 0.05), p["iron_fence"])
            sc.box((s_mid, 0.0, 0.42), (step - 0.40, 0.05, 0.05), p["iron_fence"])
            n_pick = max(4, int(round((step - 0.5) / 0.52)))
            for kp in range(n_pick):
                sp = s_here + 0.32 + kp * ((step - 0.64) / max(1, n_pick - 1))
                sc.box((sp, 0.0, 0.96), (0.035, 0.035, 1.12), p["iron_fence"])
    if gate_t is not None:
        g0, g1 = gate_t
        for gs in (g0, g1):
            if x0 + (gs / ln) * dx <= -13000.45:
                sc.box((gs, 0.0, 1.04), (0.62, 0.62, 2.08), p["gate_granite"])
                sc.box((gs, 0.0, 2.12), (0.74, 0.74, 0.09), p["booth_roof"])
        if gate_title and x0 + ((g0 - 1.8) / ln) * dx <= -13001.5:
            sc.box((g0 - 1.65, -0.05, 0.92), (2.75, 0.44, 1.84), p["gate_granite"])
            sc.box((g0 - 1.65, -0.05, 1.88), (2.90, 0.54, 0.08), p["booth_roof"])
            sc.text_3d(gate_title, (g0 - 1.65, -0.30, 1.04), 0.25, p["inox"], local_yaw=0.0, max_width=2.45, bold=True, depth=0.02)
        sc.box((0.5 * (g0 + g1), 1.85, 0.01), (g1 - g0 - 0.5, 4.2, 0.02), p["campus_grey"])


def _build_gaoli_2000_building(root, p: dict) -> None:
    """Triangulated 5-story Gaoli 2000 R&D Building (`SD_03_*`, `BD_003 N02-GL-F/R` & `01-agent6 Q06-GL-F/R`).

    Verified 3D hierarchy (`shape01` -> `detail02` upgraded with `Q06-GL-F/R`):
      - 1F (`z = 0..4.25 m`): Open yellow-brick square-pier colonnade (`1.92 m` recessed under-eave walkway, soffit beams,
        zero retail shops!) + tall 3-facet dark-glass SW corner opening (`0.56 m` plinth, no white guardrail at 1F) +
        recessed Main Entrance Vestibule (`y = 3.05 m`, framed double glass doors, pull handles, side transoms & warm lobby).
      - 2F-4F (`3` yellow-brick upper stories, `fh = 4.10 m`, `z = 4.25..16.55 m` + `0.45 m` 4F parapet = `17.00 m`):
        * True unobstructed 3-facet SW corner curtain-wall opening (`West return + 45-deg chamfer + South return`)
          with dark-green reflective glass, interior concrete floor slabs/dark room cavity, charcoal mullions, and 3-bar
          white tubular guardrails on 2F, 3F, 4F.
        * South facade (`len_x = 39.40 m`, verified on `Q06-GL-R`): 1 transition single-window bay (`x = 3.55..7.75 m`)
          adjacent to SW corner + 4 wide structural colonnade bays (`x = 7.75..38.95 m`, `pitch = 7.80 m`) where each
          wide bay carries TWO recessed 3-pane white-framed windows on 2F-4F (with flat flush yellow brick between them)
          and ONE continuous wide 6-pane tall white-framed window / vestibule across the 1F colonnade span!
        * West gable wall: full-height brick wall (`z = 0..19.75 m`, solid 1F base, 6 vertical brick fins) with
          3 rows x 2 columns of recessed small white-framed windows in the middle panels.
      - 5F (`z = 17.00..19.75 m`): Recessed south clerestory glass penthouse + SW corner terrace 3-bar white guardrail.
      - Roof (`z = 20.06 m`): Cantilevered white lattice pergola supported by white columns on 4F south piers and west brackets.
    """
    ox, oy, _ = ORIGIN
    sw_wx, sw_wy = pt5(64.25, 23.90)
    b_yaw = YAW5 + math.radians(0.35)
    b = root.child((sw_wx - ox, sw_wy - oy, 0.14), b_yaw)

    stone_warm = p["haohai_stone"]
    dark_cavity = p["interior_wall"]

    len_x = 39.40
    dep_y = 24.60
    z_1f = 4.25
    fh = 4.10
    n_brick_upper = 3  # 2F, 3F, 4F
    z_4f_top = z_1f + n_brick_upper * fh  # 16.55
    z_parapet = 17.00
    z_5f_top = 19.75

    # 1. Ground Floor (1F): Deep recessed office backdrop (`y >= 2.15 m`, notched to `y >= 3.25 m` at main lobby)
    b.box((0.5 * (3.65 + len_x), 0.5 * (3.30 + dep_y), 0.5 * z_1f), (len_x - 3.65, dep_y - 3.30, z_1f), dark_cavity)
    # Solid 1F West Gable Wall (`y = 3.45 .. dep_y`), East Gable Wall (`y = 0.0 .. dep_y`), North Rear Wall & Colonnade Floor
    b.box((0.36, 0.5 * (3.45 + dep_y), 0.5 * z_1f), (0.72, dep_y - 3.45, z_1f), p["yellow_brick"])
    b.box((len_x - 0.38, 0.5 * dep_y, 0.5 * z_1f), (0.76, dep_y, z_1f), p["yellow_brick"])
    b.box((0.5 * len_x, dep_y - 0.36, 0.5 * z_1f), (len_x, 0.72, z_1f), p["yellow_brick"])
    # Raised 6 cm granite colonnade walkway threshold & deep dark under-eave ceiling soffit (`y = 0.0 .. 2.05 m`)
    b.box((0.5 * (3.45 + len_x), 1.04, 0.03), (len_x - 3.45, 2.08, 0.06), p["booth_roof"])
    b.box((0.5 * (3.45 + len_x), 1.02, z_1f - 0.14), (len_x - 3.45, 2.04, 0.28), p["tan_band"])
    b.box((0.5 * (3.55 + len_x - 0.4), 1.15, z_1f - 0.29), (len_x - 4.15, 1.50, 0.04), dark_cavity)

    # 2. Dark interior core behind 2F-4F punched windows (`strictly convex`, tucked cleanly behind west & south reveals)
    core_2_4 = Polygon([
        (2.35, 0.62), (len_x - 0.55, 0.62), (len_x - 0.55, dep_y - 0.55),
        (0.68, dep_y - 0.55), (0.68, 2.35),
    ])
    b.extrude_shapely(orient(core_2_4, sign=1.0), z_1f, z_4f_top, wall_mat=dark_cavity, top_mat=p["booth_roof"])
    b.box((0.5 * len_x, dep_y - 0.28, 0.5 * (z_1f + z_5f_top)), (len_x, 0.56, z_5f_top - z_1f), p["yellow_brick"])
    b.box((len_x - 0.32, 0.5 * (1.45 + dep_y), 0.5 * (z_1f + z_5f_top)), (0.64, dep_y - 1.45, z_5f_top - z_1f), p["yellow_brick"])
    b.box((len_x - 0.32, 0.73, 0.5 * (z_1f + z_parapet)), (0.64, 1.46, z_parapet - z_1f), p["yellow_brick"])

    # 3. SW 3-Facet Corner Glass Curtain Wall (`1F` dark glass opening + `2F, 3F, 4F` dark-green glass with 3-bar white railings!)
    c_pts = [(0.08, 3.35), (0.08, 1.50), (1.50, 0.08), (3.35, 0.08)]
    rail_pts = [(-0.04, 3.35), (-0.04, 1.46), (1.46, -0.04), (3.35, -0.04)]
    b.box((3.95, 2.25, 0.5 * z_parapet), (0.24, 3.50, z_parapet), dark_cavity)
    b.box((2.25, 3.95, 0.5 * z_parapet), (3.50, 0.24, z_parapet), dark_cavity)

    sp_quads = [
        orient(Polygon([(0.00, 3.42), (0.00, 1.48), (0.42, 1.66), (0.42, 3.42)]), sign=1.0),
        orient(Polygon([(0.00, 1.48), (1.48, 0.00), (1.66, 0.42), (0.42, 1.66)]), sign=1.0),
        orient(Polygon([(1.48, 0.00), (3.42, 0.00), (3.42, 0.42), (1.66, 0.42)]), sign=1.0),
    ]
    sp_outer_quads = [
        orient(Polygon([(-0.04, 3.44), (-0.04, 1.46), (0.36, 1.64), (0.36, 3.44)]), sign=1.0),
        orient(Polygon([(-0.04, 1.46), (1.46, -0.04), (1.64, 0.36), (0.36, 1.64)]), sign=1.0),
        orient(Polygon([(1.46, -0.04), (3.44, -0.04), (3.44, 0.36), (1.64, 0.36)]), sign=1.0),
    ]
    # Real interior concrete floor slabs visible behind corner glass (`1F` ceiling, `2F`, `3F`, `4F`)
    corner_slab = orient(Polygon([(0.16, 3.40), (0.16, 1.54), (1.54, 0.16), (3.85, 0.16), (3.85, 3.85), (0.16, 3.85)]), sign=1.0)
    for sq in sp_quads:
        b.extrude_shapely(sq, 0.0, 0.56, wall_mat=p["tan_band"], top_mat=p["cream_trim"])
    for fi_c in range(n_brick_upper + 1):
        zb_s = z_1f + fi_c * fh
        b.extrude_shapely(corner_slab, zb_s - 0.12, zb_s + 0.14, wall_mat=p["booth_roof"], top_mat=p["booth_roof"])
        if fi_c < n_brick_upper:
            for sq in sp_outer_quads:
                b.extrude_shapely(sq, zb_s - 0.16, zb_s + 0.24, wall_mat=p["tan_band"], top_mat=p["tan_band"])
            for sq in sp_quads:
                b.extrude_shapely(sq, zb_s + 0.24, zb_s + 0.52, wall_mat=p["yellow_brick"], top_mat=p["booth_roof"])
        else:
            for sq in sp_outer_quads:
                b.extrude_shapely(sq, zb_s - 0.16, zb_s + 0.20, wall_mat=p["tan_band"], top_mat=p["tan_band"])
            for sq in sp_quads:
                b.extrude_shapely(sq, zb_s + 0.20, z_parapet - 0.08, wall_mat=p["yellow_brick"], top_mat=p["cream_trim"])
            for sq in sp_outer_quads:
                b.extrude_shapely(sq, z_parapet - 0.08, z_parapet, wall_mat=p["cream_trim"], top_mat=p["cream_trim"])

    tier_specs = [(0.56, z_1f - 0.16, False, p["office_glass"])] + [
        (z_1f + fi * fh + 0.52, z_1f + (fi + 1) * fh - 0.16, True, p["corner_glass"])
        for fi in range(n_brick_upper)
    ]
    for z_g0, z_g1, has_rail, g_mat in tier_specs:
        z_gm = 0.5 * (z_g0 + z_g1)
        gh = z_g1 - z_g0
        z_transom = z_g1 - 0.72
        for (ax, ay), (bx, by) in zip(c_pts, c_pts[1:]):
            f_yaw = math.atan2(by - ay, bx - ax)
            f_len = math.hypot(bx - ax, by - ay)
            fc = b.child((ax, ay, 0.0), f_yaw)
            fc.quad((0.02, 0.0, z_g0), (f_len - 0.02, 0.0, z_g0), (f_len - 0.02, 0.0, z_g1), (0.02, 0.0, z_g1), g_mat)
            for xm_f in (0.03, 0.5 * f_len, f_len - 0.03):
                fc.box((xm_f, -0.02, z_gm), (0.065, 0.09, gh), p["booth_dark"])
            fc.box((0.5 * f_len, -0.025, z_transom), (f_len, 0.08, 0.055), p["booth_dark"])
            fc.box((0.5 * f_len, -0.02, z_g0 + 0.03), (f_len, 0.09, 0.06), p["booth_dark"])
        if has_rail:
            for (rx0, ry0), (rx1, ry1) in zip(rail_pts, rail_pts[1:]):
                for dz_r in (0.24, 0.50, 0.76):
                    b.cylinder((rx0, ry0, z_g0 + dz_r), (rx1, ry1, z_g0 + dz_r), 0.024, p["trellis_white"], 6)
                b.cylinder((rx0, ry0, z_g0 + 0.02), (rx0, ry0, z_g0 + 0.80), 0.022, p["trellis_white"], 6)
            b.cylinder((rail_pts[-1][0], rail_pts[-1][1], z_g0 + 0.02), (rail_pts[-1][0], rail_pts[-1][1], z_g0 + 0.80), 0.022, p["trellis_white"], 6)

    terrace_rail_pts = [(-0.02, 3.55), (-0.02, 1.46), (1.46, -0.02), (4.40, -0.02)]
    for (rx0, ry0), (rx1, ry1) in zip(terrace_rail_pts, terrace_rail_pts[1:]):
        for dz_tr in (0.26, 0.54, 0.82):
            b.cylinder((rx0, ry0, z_parapet + dz_tr), (rx1, ry1, z_parapet + dz_tr), 0.024, p["trellis_white"], 6)
        b.cylinder((rx0, ry0, z_parapet), (rx0, ry0, z_parapet + 0.86), 0.024, p["trellis_white"], 6)
    b.cylinder((4.40, -0.02, z_parapet), (4.40, -0.02, z_parapet + 0.86), 0.024, p["trellis_white"], 6)

    # 4. South Facade (`1` transition bay `x = 3.55..7.75` + `4` wide colonnade spans `x = 7.75..38.95, pitch = 7.80 m`)!
    def _emit_punched_south_span(x_left: float, x_right: float, windows: list[tuple[float, float, int]]) -> None:
        """Emit upper 2F-4F brick spandrels & punched recessed windows `(win_cx, win_w, n_panes)` sorted by `win_cx`."""
        span_w = x_right - x_left
        span_cx = 0.5 * (x_left + x_right)
        b.box((span_cx, 0.16, z_4f_top + 0.12), (span_w, 0.36, 0.24), p["tan_band"])
        b.box((span_cx, 0.18, 0.5 * (z_4f_top + 0.24 + z_parapet - 0.08)), (span_w, 0.36, z_parapet - 0.08 - (z_4f_top + 0.24)), p["yellow_brick"])
        b.box((span_cx, 0.15, z_parapet - 0.04), (span_w, 0.42, 0.08), p["cream_trim"])
        for fi in range(n_brick_upper):
            zf0 = z_1f + fi * fh
            wz0 = zf0 + 0.96
            wz1 = zf0 + fh - 0.86
            wh = wz1 - wz0
            wzm = 0.5 * (wz0 + wz1)
            b.box((span_cx, 0.15, zf0 + 0.06), (span_w, 0.38, 0.40), p["tan_band"])
            b.box((span_cx, 0.18, 0.5 * (zf0 + 0.26 + wz0)), (span_w, 0.36, wz0 - (zf0 + 0.26)), p["yellow_brick"])
            b.box((span_cx, 0.18, 0.5 * (wz1 + zf0 + fh - 0.14)), (span_w, 0.36, (zf0 + fh - 0.14) - wz1), p["yellow_brick"])
            cur_x = x_left
            for w_cx, w_w, n_p in windows:
                w_l, w_r = w_cx - 0.5 * w_w, w_cx + 0.5 * w_w
                if w_l - cur_x > 0.03:
                    b.box((0.5 * (cur_x + w_l), 0.18, wzm), (w_l - cur_x, 0.36, wh), p["yellow_brick"])
                cur_x = w_r
                b.box((w_cx, 0.09, wz0 - 0.04), (w_w + 0.12, 0.24, 0.08), p["cream_trim"])
                b.quad((w_l, 0.23, wz0), (w_r, 0.23, wz0), (w_r, 0.23, wz1), (w_l, 0.23, wz1), p["office_glass"])
                for sx_f in (-0.5 * w_w + 0.03, 0.5 * w_w - 0.03):
                    b.box((w_cx + sx_f, 0.16, wzm), (0.065, 0.13, wh), p["win_frame_w"])
                for sz_f in (wz0 + 0.03, wz1 - 0.03, wz1 - 0.58):
                    b.box((w_cx, 0.16, sz_f), (w_w, 0.13, 0.06), p["win_frame_w"])
                for kp in range(1, n_p):
                    xm_p = w_l + kp * (w_w / n_p)
                    b.box((xm_p, 0.17, wzm), (0.055, 0.10, wh), p["win_frame_w"])
            if x_right - cur_x > 0.03:
                b.box((0.5 * (cur_x + x_right), 0.18, wzm), (x_right - cur_x, 0.36, wh), p["yellow_brick"])

    def _emit_1f_office_window_wall(x0_w: float, x1_w: float, n_panes: int, y_wall: float = 1.92) -> None:
        w_span = x1_w - x0_w
        cx_w = 0.5 * (x0_w + x1_w)
        z_sill = 0.50
        z_head = z_1f - 0.30
        wh1 = z_head - z_sill
        zm1 = 0.5 * (z_sill + z_head)
        b.box((cx_w, y_wall + 0.10, 0.5 * z_sill), (w_span + 0.08, 0.34, z_sill), p["yellow_brick"])
        b.box((cx_w, y_wall + 0.02, z_sill + 0.02), (w_span + 0.10, 0.22, 0.05), p["cream_trim"])
        b.box((cx_w, y_wall + 0.36, 0.5 * z_1f), (w_span, 0.12, z_1f), dark_cavity)
        b.quad((x0_w, y_wall, z_sill + 0.04), (x1_w, y_wall, z_sill + 0.04),
               (x1_w, y_wall, z_head), (x0_w, y_wall, z_head), p["shop_glass"])
        for km in range(n_panes + 1):
            xm = x0_w + km * (w_span / n_panes)
            b.box((xm, y_wall - 0.04, zm1), (0.075, 0.11, wh1), p["win_frame_w"])
        for z_bar in (z_sill + 0.06, z_sill + 0.62, z_head - 0.76, z_head - 0.03):
            b.box((cx_w, y_wall - 0.04, z_bar), (w_span, 0.11, 0.072), p["win_frame_w"])

    def _emit_1f_recessed_vestibule(x0_v: float, x1_v: float) -> None:
        """Deep recessed office main entrance lobby (`y = 1.92 -> 3.04 m`, continuous white upper transom & double glass doors)."""
        vw = x1_v - x0_v
        vcx = 0.5 * (x0_v + x1_v)
        z_head = z_1f - 0.30
        z_portal = z_head - 0.76  # aligns seamlessly with adjacent 1F window upper transom bar!
        z_door = 2.46
        # Continuous 3-pane white-framed upper transom glass at `y = 1.92` (`z = z_portal .. z_head`)
        b.quad((x0_v, 1.92, z_portal), (x1_v, 1.92, z_portal), (x1_v, 1.92, z_head), (x0_v, 1.92, z_head), p["shop_glass"])
        for ktr in range(4):
            xtr = x0_v + ktr * (vw / 3.0)
            b.box((xtr, 1.88, 0.5 * (z_portal + z_head)), (0.072, 0.11, z_head - z_portal), p["win_frame_w"])
        for zb_t in (z_portal, z_head - 0.03):
            b.box((vcx, 1.88, zb_t), (vw, 0.11, 0.075), p["win_frame_w"])
        # Side white-framed portal jambs & recessed alcove walls (`y = 1.92 .. 3.06`) + warm soffit downlight
        for x_j in (x0_v + 0.07, x1_v - 0.07):
            b.box((x_j, 2.48, 0.5 * z_portal), (0.16, 1.20, z_portal), p["portal_white"])
            b.box((x_j, 1.88, 0.5 * z_portal), (0.085, 0.12, z_portal), p["win_frame_w"])
        b.box((vcx, 2.48, 0.035), (vw, 1.24, 0.07), p["rustic_granite"])
        b.box((vcx, 2.48, z_portal + 0.05), (vw, 1.18, 0.10), p["portal_white"])
        b.box((vcx, 2.50, z_portal - 0.01), (vw - 0.65, 0.44, 0.03), p["interior_light"])
        b.box((vcx, 3.62, 1.60), (vw - 0.25, 0.14, 3.05), p["tan_band"])
        b.box((vcx, 3.52, 2.55), (1.75, 0.06, 0.36), p["interior_light"])
        # Recessed glazed entrance screen & double glass doors (`y = 2.98`) with white/silver stiles & stainless handles
        door_half = 0.90
        b.quad((x0_v + 0.14, 2.98, 0.07), (x1_v - 0.14, 2.98, 0.07),
               (x1_v - 0.14, 2.98, z_portal), (x0_v + 0.14, 2.98, z_portal), p["shop_glass"])
        b.box((vcx, 2.95, z_door + 0.03), (vw - 0.24, 0.09, 0.07), p["win_frame_w"])
        for sgn in (-1.0, 1.0):
            b.box((vcx + sgn * door_half, 2.95, 0.5 * z_portal), (0.072, 0.09, z_portal), p["win_frame_w"])
            b.box((vcx + sgn * 0.036, 2.94, 0.5 * z_door), (0.056, 0.08, z_door), p["win_frame_w"])
            b.box((vcx + sgn * 0.45, 2.94, 0.13), (door_half - 0.08, 0.07, 0.12), p["alu_silver"])
            b.cylinder((vcx + sgn * 0.14, 2.87, 0.92), (vcx + sgn * 0.14, 2.87, 1.54), 0.018, p["inox"], 8)

    # Pier #0 (`x = 3.55`) & Transition Bay 0 (`x = 3.55 .. 7.75`, 1 upper 3-pane window + 1F 3-pane tall window)
    b.box((3.56, 0.34, 0.22), (0.62, 0.78, 0.44), stone_warm)
    b.box((3.56, 0.34, 0.5 * z_1f), (0.56, 0.72, z_1f), p["yellow_brick"])
    b.box((3.56, 0.12, 0.5 * (z_1f + z_parapet)), (0.52, 0.32, z_parapet - z_1f), p["yellow_brick"])
    _emit_punched_south_span(3.82, 7.38, [(5.55, 2.08, 3)])
    _emit_1f_office_window_wall(3.92, 7.32, n_panes=3)

    # 4 Wide Structural Colonnade Spans (`x = 7.75 .. 38.95`, `pitch = 7.80 m`, verified on `Q06-GL-R`!)
    bay_x0 = 7.75
    n_wide_bays = 4
    pitch = 7.80
    for bi in range(n_wide_bays + 1):
        px = bay_x0 + bi * pitch
        # Grounded square 1F brick colonnade pier + granite base plinth + transverse colonnade ceiling beam + upper pilaster
        b.box((px, 0.36, 0.22), (0.84, 0.86, 0.44), stone_warm)
        b.box((px, 0.36, 0.5 * z_1f), (0.76, 0.80, z_1f), p["yellow_brick"])
        b.box((px, 1.02, z_1f - 0.18), (0.68, 1.96, 0.34), p["tan_band"])
        b.box((px, 0.11, 0.5 * (z_1f + z_parapet)), (0.72, 0.32, z_parapet - z_1f), p["yellow_brick"])
        if bi < n_wide_bays:
            cx = px + 0.5 * pitch
            # TWO recessed 3-pane white-framed windows per wide structural span on 2F-4F (with flat yellow brick between them!)
            _emit_punched_south_span(
                px + 0.36,
                px + pitch - 0.36,
                [(cx - 1.84, 2.22, 3), (cx + 1.84, 2.22, 3)],
            )
            # Soffit recessed downlight fixture inside the colonnade ceiling bay
            b.box((cx, 1.05, z_1f - 0.28), (1.40, 0.28, 0.03), p["interior_light"])
            if bi == 2:
                # Main Bay 3 (`x = 23.35 .. 31.15`): Recessed Main Building Entrance Vestibule (`width 3.40 m`) + east 3-pane window!
                _emit_1f_recessed_vestibule(px + 0.52, px + 3.92)
                _emit_1f_office_window_wall(px + 4.02, px + pitch - 0.44, n_panes=3)
            else:
                # Continuous wide 6-pane white-framed tall office window spanning the entire `7.80 m` colonnade bay!
                _emit_1f_office_window_wall(px + 0.44, px + pitch - 0.44, n_panes=6)

    b.box((39.20, 0.18, 0.5 * z_parapet), (0.42, 0.36, z_parapet), p["yellow_brick"])

    # 5. West Gable Wall (`y = 3.36 .. dep_y`): Full-height yellow brick (`z = 19.75 m`) with `3 x 2` small windows
    w_len = dep_y - 3.36
    b.box((0.36, 3.36 + 0.5 * w_len, 0.5 * (z_1f + z_5f_top)), (0.44, w_len, z_5f_top - z_1f), p["yellow_brick"])
    b.box((0.18, 3.36 + 0.5 * w_len, z_5f_top - 0.05), (0.44, w_len, 0.10), p["cream_trim"])
    for fi_w in range(n_brick_upper + 1):
        zbw = z_1f + fi_w * fh
        b.box((0.08, 3.36 + 0.5 * w_len, zbw + 0.06), (0.28, w_len, 0.38), p["tan_band"])

    w_fins_y = [3.55, 8.05, 11.95, 15.85, 20.15, dep_y - 0.22]
    for yf in w_fins_y:
        b.box((0.08, yf, 0.5 * z_5f_top), (0.28, 0.56, z_5f_top), p["yellow_brick"])
    for wy_c in (0.5 * (8.05 + 11.95), 0.5 * (11.95 + 15.85)):
        for fi_w in range(n_brick_upper):
            wzw = z_1f + fi_w * fh + 1.95
            b.box((0.13, wy_c, wzw), (0.08, 0.92, 1.62), p["win_frame_w"])
            b.quad((0.08, wy_c + 0.39, wzw - 0.74), (0.08, wy_c - 0.39, wzw - 0.74),
                   (0.08, wy_c - 0.39, wzw + 0.74), (0.08, wy_c + 0.39, wzw + 0.74), p["office_glass"])
            b.box((0.075, wy_c, wzw + 0.26), (0.04, 0.78, 0.055), p["win_frame_w"])
            b.box((0.07, wy_c, wzw - 0.80), (0.14, 1.00, 0.07), p["cream_trim"])

    # 6. 5F Recessed Rooftop Clerestory Penthouse (`z = 17.00 .. 19.75 m`)
    pent_x0, pent_x1 = 1.48, len_x - 0.45
    pent_w = pent_x1 - pent_x0
    pent_cx = 0.5 * (pent_x0 + pent_x1)
    b.box((pent_cx, 0.5 * (1.52 + dep_y - 0.4), 0.5 * (z_parapet + z_5f_top)), (pent_w, dep_y - 1.92, z_5f_top - z_parapet), p["portal_white"])
    b.quad((pent_x0 + 0.2, 1.46, z_parapet + 0.25), (pent_x1 - 0.2, 1.46, z_parapet + 0.25),
           (pent_x1 - 0.2, 1.46, z_5f_top - 0.32), (pent_x0 + 0.2, 1.46, z_5f_top - 0.32), p["sky_curtain"])
    n_cm = 18
    for kcm in range(n_cm + 1):
        xcm = pent_x0 + 0.2 + kcm * ((pent_w - 0.4) / n_cm)
        b.box((xcm, 1.44, 0.5 * (z_parapet + z_5f_top)), (0.08, 0.12, z_5f_top - z_parapet - 0.4), p["trellis_white"])
    b.box((pent_cx, 1.40, z_5f_top - 0.16), (pent_w + 0.2, 0.26, 0.32), p["trellis_white"])
    b.quad((1.44, 3.48, z_parapet + 0.25), (1.44, 1.52, z_parapet + 0.25),
           (1.44, 1.52, z_5f_top - 0.32), (1.44, 3.48, z_5f_top - 0.32), p["sky_curtain"])
    b.box((1.42, 2.50, 0.5 * (z_parapet + z_5f_top)), (0.10, 0.08, z_5f_top - z_parapet - 0.4), p["trellis_white"])

    # 7. Cantilevered White Roof Lattice Pergola (`z_tr = 20.06 m`)
    z_tr = 20.06
    out_w = 1.45
    out_s = 1.45
    out_e = 1.10
    b.beam((-out_w, -out_s, z_tr), (len_x + out_e, -out_s, z_tr), 0.22, 0.24, p["trellis_white"])
    b.beam((-out_w, -out_s, z_tr), (-out_w, dep_y + 0.45, z_tr), 0.22, 0.24, p["trellis_white"])
    b.beam((len_x + out_e, -out_s, z_tr), (len_x + out_e, 1.60, z_tr), 0.20, 0.22, p["trellis_white"])
    b.beam((0.18, 0.14, z_tr), (len_x + 0.2, 0.14, z_tr), 0.18, 0.20, p["trellis_white"])
    b.beam((0.18, 0.14, z_tr), (0.18, dep_y + 0.2, z_tr), 0.18, 0.20, p["trellis_white"])

    post_xs = [0.22, 3.56] + [bay_x0 + bi * pitch for bi in range(n_wide_bays + 1)]
    for px_p in post_xs:
        b.box((px_p, 0.14, 0.5 * (z_parapet + z_tr)), (0.22, 0.22, z_tr - z_parapet), p["trellis_white"])

    nx_r = 22
    for kr in range(nx_r + 1):
        xr = -out_w + kr * ((len_x + out_e + out_w) / nx_r)
        b.beam((xr, -out_s, z_tr), (xr, 1.56, z_tr), 0.13, 0.18, p["trellis_white"])

    ny_r = 13
    for kr_y in range(1, ny_r + 1):
        yr = -out_s + kr_y * ((dep_y + 0.45 + out_s) / ny_r)
        b.beam((-out_w, yr, z_tr), (1.48, yr, z_tr), 0.13, 0.18, p["trellis_white"])
        if 3.55 <= yr <= dep_y:
            b.box((0.18, yr, 0.5 * (z_5f_top + z_tr)), (0.18, 0.18, z_tr - z_5f_top + 0.12), p["trellis_white"])


def _scissor_gate(scope, p: dict, x0: float, x1: float, y: float, height: float = 1.44, curved_top: bool = False) -> None:
    span = abs(x1 - x0)
    n_seg = max(5, int(round(span / 0.34)))
    dx = (x1 - x0) / n_seg
    sgn = 1.0 if x1 > x0 else -1.0
    # Top & bottom horizontal stainless guide bars + wheeled bottom bogies
    for dy_g in (-0.11, 0.11):
        scope.beam((x0, y + dy_g, height - 0.05), (x1, y + dy_g, height - 0.05), 0.020, 0.024, p["inox"])
        scope.beam((x0, y + dy_g, 0.08), (x1, y + dy_g, 0.08), 0.022, 0.024, p["inox"])
    for i in range(n_seg):
        xa, xb = x0 + i * dx, x0 + (i + 1) * dx
        for dy_g in (-0.11, 0.11):
            scope.cylinder((xa, y + dy_g, 0.05), (xa, y + dy_g, height), 0.016, p["inox"], 6)
            scope.beam((xa, y + dy_g, 0.10), (xb, y + dy_g, height - 0.08), 0.017, 0.021, p["inox"])
            scope.beam((xa, y + dy_g, height - 0.08), (xb, y + dy_g, 0.10), 0.017, 0.021, p["inox"])
        if curved_top:
            scope.beam((xa, y - 0.11, height), (xa, y + 0.11, height), 0.018, 0.018, p["inox"])
        if i % 2 == 0:
            scope.cylinder((xa, y - 0.16, 0.035), (xa, y + 0.16, 0.035), 0.034, p["cone_black"], 8)
    # Motorized stainless drive head cabinet with dark LED screen & red reflector strip (`SD_detail_02`!)
    hx = x1 + sgn * 0.21
    scope.box((hx, y, 0.5 * (height + 0.08)), (0.40, 0.48, height + 0.06), p["inox"])
    scope.box((hx, y - 0.245, height - 0.24), (0.30, 0.02, 0.16), p["booth_dark"])
    scope.box((hx, y - 0.248, height - 0.44), (0.28, 0.02, 0.09), p["boom_red"])
    scope.box((hx + sgn * 0.205, y, height - 0.24), (0.02, 0.34, 0.14), p["booth_dark"])


def _build_campus_gate_complex(root, p: dict) -> None:
    """Verified Campus Gate Complex (`SD_detail_02`, `SD_03_facade`, `N02-GL-F/R` & `Q06-GL-F/R`).

    Reconciled elements & clearances:
      1. West `昊海大厦` wrought-iron fence (`s = 17.5..39.2, v = 9.35`) + small pitched-roof bicycle shed (`s = 38.4, v = 12.1`).
      2. Black granite gate sign wall (`s = 39.35..45.20, v = 10.65`), replacing conflicting `"高立二千大厦"` text with
         verified `"昊海大厦 / HAOHAI BUILDING"` on the east-center panel (`Q06-GL-F` & `SD_03_facade` left edge).
      3. Main stainless scissor gate (`s = 45.35..51.80, v = 10.95, h = 1.46 m`) clear of `sp_post` at `(45.8, 12.2)`.
      4. Composite Guard Booth (`s = 52.30..55.15, v = 11.45..14.30`):
         - Front-west black granite/metal monolith pier (`嵌暗铜门牌`) + granite apron divider curb (`s = 53.68, v = 5.34..11.45`),
         - Light-grey aluminum-framed multi-window guard cabin (`#adb2b7`) + wide cantilevered bullnose slab roof + rooftop split AC.
      5. East curved-top low scissor barrier (`s = 55.15..57.55, h = 1.12 m`), parcel boxes, `5.1 m` unobstructed vehicle
         entry throat (`s = 57.6..62.7`), east-side card-reader & red-white boom-gate island (`v = 14.5`, clear of parked cars!),
         and continuous east perimeter wrought-iron fence (`s >= 64.2, v = 9.40`).
    """
    ox, oy, _ = ORIGIN
    g = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    bz = 0.14

    # 1. West Wrought-Iron Courtyard Fence (`昊海大厦` frontage `s = 17.5..39.0, v = 9.35`, clear of sidewalk `v <= 8.80`)
    for kw_f in range(5):
        sw_p = 18.2 + kw_f * 5.2
        g.box((sw_p, 9.38, bz + 0.86), (0.50, 0.50, 1.72), p["rustic_granite"])
        g.box((sw_p, 9.38, bz + 1.76), (0.58, 0.58, 0.08), p["booth_roof"])
        if kw_f < 4:
            g.box((sw_p + 2.6, 9.38, bz + 0.18), (4.72, 0.28, 0.36), p["haohai_base"])
            g.box((sw_p + 2.6, 9.38, bz + 1.48), (4.72, 0.05, 0.05), p["iron_fence"])
            g.box((sw_p + 2.6, 9.38, bz + 0.44), (4.72, 0.05, 0.05), p["iron_fence"])
            for rf_w in range(7):
                g.box((sw_p + 0.55 + rf_w * 0.68, 9.38, bz + 0.96), (0.038, 0.038, 1.08), p["iron_fence"])

    # Small pitched-roof courtyard shed behind west end of black granite wall (`N02-GL-F` & `Q06-GL-F` visual anchor!)
    shed = g.child((38.4, 12.15, bz), 0.0)
    for sx_s in (-1.45, 1.45):
        for sy_s in (-0.85, 0.85):
            shed.box((sx_s, sy_s, 1.15), (0.10, 0.10, 2.30), p["booth_dark"])
    shed.beam((-1.65, -0.52, 2.38), (1.65, -0.52, 2.38), 1.18, 0.08, p["booth_cabin"])
    shed.beam((-1.65, 0.52, 2.38), (1.65, 0.52, 2.38), 1.18, 0.08, p["booth_cabin"])
    shed.box((0.0, 0.0, 2.58), (3.35, 0.42, 0.18), p["teal_roof"])

    # 2. West Black Granite Sign Wall (`s = 39.35..45.20, v = 10.65`, verified `昊海大厦 / HAOHAI BUILDING`)
    bw_cx = 42.15
    bw_len = 5.60
    g.box((bw_cx, 10.65, bz + 0.08), (bw_len + 0.16, 0.64, 0.16), p["haohai_base"])
    g.box((bw_cx, 10.65, bz + 0.98), (bw_len, 0.54, 1.84), p["gate_granite"])
    g.box((bw_cx, 10.65, bz + 1.94), (bw_len + 0.18, 0.64, 0.08), p["booth_dark"])
    # Taller east end pier at driveway mouth (`s = 45.02`) + vertical granite panel seams
    g.box((45.02, 10.65, bz + 1.04), (0.58, 0.64, 2.08), p["gate_granite"])
    g.box((45.02, 10.65, bz + 2.11), (0.68, 0.72, 0.07), p["booth_roof"])
    for s_seam in (40.75, 42.15, 43.55):
        g.box((s_seam, 10.37, bz + 0.98), (0.03, 0.03, 1.78), p["haohai_base"])
    # Verified understated brushed-metal relief lettering on east-center panel (`Q06-GL-F` & `SD_03_facade` left border!)
    g.text_3d("昊海大厦", (43.55, 10.36, bz + 1.18), 0.25, p["inox"], local_yaw=0.0, max_width=2.15, bold=True, depth=0.025)
    g.text_3d("HAOHAI BUILDING", (43.55, 10.36, bz + 0.84), 0.11, p["alu_silver"], local_yaw=0.0, max_width=2.15, bold=True, depth=0.018)

    # 3. Main West Stainless Retractable Scissor Gate (`s = 45.35 .. 51.75, v = 10.95`)
    _scissor_gate(g.child((0.0, 0.0, bz)), p, 45.35, 51.75, 10.95, height=1.46)

    # 4. Composite Guard Booth (`前黑石材方墩 + 后浅灰铝合金大窗值班亭 + 圆角宽挑檐顶板 + 空调外机`, `SD_detail_02`!)
    #    - Granite apron divider curb running from booth front pier (`v = 11.45`) down to `(s = 53.68, v = 5.34)`!
    div_pts = [
        (53.59, 5.34, 0.048), (53.77, 5.34, 0.048), (53.77, 11.48, 0.195), (53.59, 11.48, 0.195),
        (53.59, 5.34, -0.01), (53.77, 5.34, -0.01), (53.77, 11.48, -0.01), (53.59, 11.48, -0.01),
    ]
    g.mesh(div_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), p["booth_roof"])

    # Booth concrete plinth
    g.box((53.72, 12.88, bz + 0.06), (2.82, 2.86, 0.12), p["rustic_granite"])
    # Light-grey aluminum glazed guard cabin (`s = 52.36..55.08, v = 11.82..14.28, z = 0.12..2.42 m`)
    g.box((53.72, 13.05, bz + 0.52), (2.68, 2.44, 0.82), p["booth_cabin"])  # lower grey spandrel skirt
    g.box((53.72, 13.05, bz + 2.28), (2.68, 2.44, 0.28), p["booth_cabin"])  # upper grey window header
    # Corner & intermediate silver-grey cabin mullions + interior dark booth desk/wall
    g.box((53.72, 13.15, bz + 1.25), (2.10, 1.85, 2.20), p["interior_wall"])
    for bx_c in (52.44, 53.85, 55.00):
        for by_c in (11.88, 14.22):
            g.box((bx_c, by_c, bz + 1.27), (0.14, 0.14, 2.28), p["booth_cabin"])
    g.box((55.00, 13.05, bz + 1.27), (0.12, 0.12, 2.28), p["booth_cabin"])
    # Cabin dark-tinted sliding windows (South, East, West faces) + white sliding sash frames!
    g.quad((53.76, 11.84, bz + 0.94), (54.94, 11.84, bz + 0.94), (54.94, 11.84, bz + 2.14), (53.76, 11.84, bz + 2.14), p["shop_glass"])
    g.box((54.35, 11.83, bz + 1.54), (0.05, 0.04, 1.18), p["win_frame_w"])
    g.quad((55.05, 11.94, bz + 0.94), (55.05, 14.16, bz + 0.94), (55.05, 14.16, bz + 2.14), (55.05, 11.94, bz + 2.14), p["shop_glass"])
    g.box((55.06, 13.05, bz + 1.54), (0.04, 2.20, 0.05), p["win_frame_w"])
    g.quad((52.39, 14.16, bz + 0.94), (52.39, 12.60, bz + 0.94), (52.39, 12.60, bz + 2.14), (52.39, 14.16, bz + 2.14), p["shop_glass"])
    # Notice board sheets on front-east grey cabin pilaster (`SD_detail_02` `x = 465..495` yellow/blue/white notices!)
    g.box((54.82, 11.81, bz + 1.72), (0.22, 0.02, 0.28), p["tone2"])
    g.box((54.82, 11.81, bz + 1.38), (0.20, 0.02, 0.24), p["win_frame_w"])

    # Prominent Front-West Black Granite/Metal Monolith Pier (`s = 52.34..53.76, v = 11.44..12.56, z = 0..2.38 m`)!
    g.box((53.05, 12.00, bz + 1.19), (1.42, 1.12, 2.38), p["gate_granite"])
    # Recessed neutral bronze address/campus plaque on south face of black monolith (`SD_detail_02` `x = 407..443`!)
    g.box((53.12, 11.425, bz + 1.54), (0.50, 0.03, 0.36), p["booth_plaque"])
    g.box((53.12, 11.412, bz + 1.54), (0.44, 0.015, 0.30), p["booth_dark"])
    # Black waste bin tucked between scissor gate head & booth west face (`SD_detail_02` `x = 318..348`)
    g.box((52.14, 11.58, bz + 0.52), (0.34, 0.40, 1.04), p["cone_black"])

    # Wide Cantilevered Rounded-Edge Flat Roof Slab (`s = 51.82..55.66, v = 11.02..14.78, z = 2.42..2.62 m`)
    g.box((53.74, 12.90, bz + 2.45), (3.58, 3.52, 0.08), p["booth_dark"])   # dark soffit shadow reveal
    g.box((53.74, 12.90, bz + 2.55), (3.84, 3.76, 0.14), p["booth_roof"])   # wide bullnose fascia overhang
    g.box((53.74, 12.90, bz + 2.63), (3.66, 3.58, 0.04), p["cream_trim"])
    # Rooftop White Split-AC Condenser Unit + dark circular fan grille (`SD_detail_02` `x = 442..492`)
    g.box((53.88, 12.25, bz + 2.90), (0.80, 0.34, 0.52), p["win_frame_w"])
    g.cylinder((54.02, 12.06, bz + 2.90), (54.02, 12.09, bz + 2.90), 0.17, p["booth_dark"], 12)

    # 5. Parcel Delivery Boxes, Curved-Top East Low Scissor Gate (`s = 55.12..57.55`) & East-Side Boom-Gate Island!
    g.box((54.48, 11.42, bz + 0.24), (0.62, 0.48, 0.48), p["cardboard"])
    g.box((54.52, 11.42, bz + 0.58), (0.42, 0.36, 0.22), p["cardboard"])
    g.box((54.88, 11.46, bz + 0.54), (0.32, 0.30, 0.18), p["portal_white"])
    _scissor_gate(g.child((0.0, 0.0, bz)), p, 55.10, 57.50, 12.05, height=1.12, curved_top=True)

    # Internal Vehicle Throat (`s = 57.7..62.7` completely clear!) + East Boom-Barrier & Masonry Card-Reader Island (`SD_detail_02` right!)
    g.box((62.95, 14.35, bz + 0.62), (0.42, 1.55, 1.24), p["cream_trim"])  # white/grey curved-top gate wall pier
    g.box((63.35, 14.35, bz + 0.72), (0.65, 0.52, 1.44), p["booth_cabin"])
    for vy_cam in (13.65, 14.85):
        g.box((62.55, vy_cam, bz + 0.64), (0.24, 0.24, 1.28), p["booth_dark"])
        g.box((62.55, vy_cam, bz + 1.32), (0.30, 0.26, 0.18), p["gate_granite"])
    g.box((62.62, 14.28, bz + 0.56), (0.34, 0.36, 1.12), p["booth_dark"])  # boom housing on east island
    for seg_i in range(6):
        ax_c = 62.35 - (seg_i + 0.5) * 0.72
        g.box((ax_c, 14.28, bz + 0.96), (0.72, 0.06, 0.08), p["boom_red"] if seg_i % 2 == 0 else p["win_frame_w"])

    # East Perimeter Wrought-Iron Fence (`s = 64.2 .. 131.4, v = 9.40`, with blue campus promo banner in bay 2 as in `Q06-GL-R`!)
    for kp_f in range(13):
        fp_s = 64.2 + kp_f * 5.6
        g.box((fp_s, 9.4, bz + 0.85), (0.48, 0.48, 1.70), p["cream_trim"])
        g.box((fp_s, 9.4, bz + 1.73), (0.54, 0.54, 0.06), p["booth_roof"])
        if kp_f < 12:
            g.box((fp_s + 2.8, 9.4, bz + 0.20), (5.15, 0.28, 0.40), p["tan_band"])
            g.box((fp_s + 2.8, 9.4, bz + 1.42), (5.15, 0.06, 0.06), p["iron_fence"])
            for rf in range(8):
                g.box((fp_s + 0.6 + rf * 0.62, 9.4, bz + 0.92), (0.04, 0.04, 1.00), p["iron_fence"])
            if kp_f == 2:
                g.box((fp_s + 2.8, 9.35, bz + 0.88), (3.60, 0.04, 0.82), p["tone0"])
    # Stepped return fence & trimmed winter hedge linking east gate pier `(63.5, 13.8)` to street fence `(64.2, 9.4)`
    # (With proper vertical pickets & stone post so no empty horizontal rail floats in front of 1F windows!)
    g.box((63.82, 11.85, bz + 0.78), (0.42, 0.42, 1.56), p["cream_trim"])
    g.beam((63.48, 13.85, bz + 0.20), (63.82, 11.85, bz + 0.20), 0.24, 0.40, p["tan_band"])
    g.beam((63.48, 13.85, bz + 1.34), (63.82, 11.85, bz + 1.34), 0.05, 0.05, p["iron_fence"])
    for kr_ret in range(5):
        tr_p = (kr_ret + 1) / 6.0
        g.box((63.48 + tr_p * 0.34, 13.85 - tr_p * 2.00, bz + 0.86), (0.036, 0.036, 0.96), p["iron_fence"])
    g.box((64.05, 10.65, bz + 0.38), (0.68, 2.05, 0.76), p["hedge_green"])

    g.box((59.6, 4.65, 0.025), (0.38, 0.38, 0.05), p["cone_black"])
    g.cylinder((59.6, 4.65, 0.05), (59.6, 4.65, 0.72), 0.14, p["cone_black"], 10, r2=0.035)

    # Campus Vehicle Gate Stations linking 4th -> 5th -> 6th St along Information Rd & Chuangye Rd (`园区车口逐段衔接`)
    _secondary_gate_station(root, p, -13012.5, 14337.4, -65.5, "上地科技园")
    _secondary_gate_station(root, p, -13083.0, 14506.9, -65.5, "自主创新园")
    _secondary_gate_station(root, p, -13107.0, 14201.5, 24.5, "信息产业园")
    _secondary_gate_station(root, p, -13179.0, 14223.8, -155.5, "华胜研发园")
    _secondary_gate_station(root, p, -13269.0, 14411.8, -155.5, "开拓科技园")
    _secondary_gate_station(root, p, -13233.0, 14480.4, 24.5, "自主创新西院")

    # Continuous Campus Perimeter Fences & Trimmed Hedges linking 5th St -> Campus Vehicle Gates -> 6th St!
    # West side of Information Rd (`5th St NW` -> `开拓科技园` gate at `Y ~ 14415` -> `6th St SW`):
    w_5a = (x_on_polyline_at_y(INFO_WEST_PTS, 14340.0) - 13.45 / W_COS, 14340.0)
    w_5b = (x_on_polyline_at_y(INFO_WEST_PTS, 14407.0) - 13.45 / W_COS, 14407.0)
    w_5c = (x_on_polyline_at_y(INFO_WEST_PTS, 14424.0) - 13.45 / W_COS, 14424.0)
    w_5d = (x_on_polyline_at_y(INFO_WEST_PTS, 14554.0) - 13.45 / W_COS, 14554.0)
    _fence_run_world(root, p, w_5a[0], w_5a[1], w_5b[0], w_5b[1])
    _fence_run_world(root, p, w_5c[0], w_5c[1], w_5d[0], w_5d[1])
    _fence_run_world(root, p, w_5d[0], w_5d[1], w_5d[0] - 22.0, w_5d[1] - 10.0)

    # East side of Information Rd (`5th St NE rotunda` -> `自主创新西院` gate at `Y ~ 14476` -> `6th St SE hedge`):
    e_5a = (x_on_polyline_at_y(INFO_EAST_PTS, 14376.0) + 13.45 / E_COS, 14376.0)
    e_5b = (x_on_polyline_at_y(INFO_EAST_PTS, 14468.0) + 13.45 / E_COS, 14468.0)
    e_5c = (x_on_polyline_at_y(INFO_EAST_PTS, 14486.0) + 13.45 / E_COS, 14486.0)
    e_5d = (x_on_polyline_at_y(INFO_EAST_PTS, 14568.5) + 13.45 / E_COS, 14568.5)
    _fence_run_world(root, p, e_5a[0], e_5a[1], e_5b[0], e_5b[1])
    _fence_run_world(root, p, e_5c[0], e_5c[1], e_5d[0], e_5d[1])
    east_link_hedge = unary_union([
        LineString([e_5a, e_5b]).buffer(0.36, cap_style=2),
        LineString([e_5c, e_5d]).buffer(0.36, cap_style=2),
    ])
    _emit_poly(root, east_link_hedge, 0.142, 0.86, p["hedge_green"])


def _build_south_4th_st_tech_complex(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    safe_clip = sbox(-13999.5, 14001.5, -13001.2, 14999.5)
    info_keep = LineString(INFO_EAST_PTS).buffer(13.45)

    raw_bldg = (
        Polygon([pt4(16.5, -29.5), pt4(47.5, -29.5), pt4(47.5, -15.6), pt4(16.5, -15.6)])
        .difference(SHICHUANG_KEEP_OUT)
        .difference(info_keep)
    )

    _emit_poly(root, raw_bldg, 0.14, 7.45, p["rustic_granite"], clip_box=safe_clip)
    for zr_c in (1.25, 3.85, 7.25):
        _emit_poly(root, raw_bldg.buffer(0.08), zr_c, zr_c + 0.22, p["cream_trim"], clip_box=safe_clip)
    for z_w1 in (1.55, 4.45):
        _emit_poly(root, raw_bldg.buffer(-0.18), z_w1, z_w1 + 1.85, p["office_glass"], clip_box=safe_clip)

    fh_tc = 3.20
    for fi_t in range(6):
        zf0 = 7.45 + fi_t * fh_tc
        is_top_glass = fi_t >= 4
        _emit_poly(root, raw_bldg, zf0, zf0 + 1.15, p["tech_red_brick"], clip_box=safe_clip)
        _emit_poly(
            root,
            raw_bldg.buffer(-0.16 if is_top_glass else -0.20),
            zf0 + 1.15,
            zf0 + fh_tc - 0.18,
            p["cyl_glass"] if is_top_glass else p["office_glass"],
            clip_box=safe_clip,
        )
        _emit_poly(root, raw_bldg, zf0 + fh_tc - 0.18, zf0 + fh_tc, p["tech_red_brick"], clip_box=safe_clip)
    _emit_poly(root, raw_bldg.buffer(0.14), 26.65, 27.15, p["rustic_granite"], clip_box=safe_clip)

    s4_sc = root.child((P4_0[0] - ox, P4_0[1] - oy, 0.0), YAW4)
    for d_pier in (17.5, 20.8, 28.0, 31.4, 34.8, 38.2, 41.6, 44.8):
        px_w, _ = pt4(d_pier, -15.55)
        if px_w <= -13003.5:
            s4_sc.box((d_pier, -15.55, 4.10), (1.15, 0.36, 6.70), p["rustic_granite"])
            s4_sc.box((d_pier, -15.55, 17.05), (1.18, 0.36, 19.20), p["tech_red_brick"])

    cx_cyl, cy_cyl = pt4(24.4, -15.3)
    cyl_poly = Point(cx_cyl, cy_cyl).buffer(2.55, quad_segs=12).difference(SHICHUANG_KEEP_OUT)
    _emit_poly(root, cyl_poly, 7.15, 7.48, p["booth_dark"], clip_box=safe_clip)
    _emit_poly(root, cyl_poly, 7.48, 26.85, p["cyl_glass"], clip_box=safe_clip)
    for fi_c in range(7):
        zc_r = 7.45 + fi_c * fh_tc
        _emit_poly(root, cyl_poly.buffer(0.05), zc_r - 0.06, zc_r + 0.06, p["alu_silver"], clip_box=safe_clip)

    s4_sc.box((34.2, -15.1, 2.05), (8.6, 1.4, 3.80), p["shop_glass"])
    s4_sc.box((34.2, -13.65, 4.08), (9.4, 3.85, 0.22), p["booth_dark"])
    s4_sc.box((34.2, -13.65, 4.22), (9.5, 3.92, 0.08), p["alu_silver"])
    for d_rod in (30.4, 32.9, 35.5, 38.0):
        s4_sc.beam((d_rod, -15.45, 5.75), (d_rod, -12.15, 4.22), 0.05, 0.05, p["inox"])
    s4_sc.box((34.2, -14.8, 3.92), (7.6, 2.0, 0.06), p["interior_light"])

    west_hedge = unary_union([
        LineString([pt4(15.2, -8.92), pt4(29.4, -8.92)]).buffer(0.42, cap_style=2),
        LineString([pt4(29.4, -8.92), pt4(29.4, -12.55)]).buffer(0.42, cap_style=2),
    ]).difference(info_keep)
    east_hedge = unary_union([
        LineString([pt4(38.0, -12.55), pt4(38.0, -8.92)]).buffer(0.42, cap_style=2),
        LineString([pt4(38.0, -8.92), pt4(57.2, -8.92)]).buffer(0.42, cap_style=2),
    ]).difference(SHICHUANG_KEEP_OUT)
    _emit_poly(root, west_hedge, 0.142, 0.92, p["hedge_green"], clip_box=safe_clip)
    _emit_poly(root, east_hedge, 0.142, 0.92, p["hedge_green"], clip_box=safe_clip)

    mon = s4_sc.child((40.5, -10.45, 0.142), 0.18)
    mon.box((0.0, 0.0, 0.16), (2.90, 0.85, 0.32), p["rustic_granite"])
    mon.box((0.0, 0.0, 0.72), (2.65, 0.56, 0.84), p["monument_white"])
    mon.text_3d("上地科技综合楼", (0.0, 0.30, 0.76), 0.25, p["gate_granite"], local_yaw=math.pi, max_width=2.35, bold=True, depth=0.025)
    mon.text_3d("上地科技综合楼", (0.0, -0.30, 0.76), 0.25, p["gate_granite"], local_yaw=0.0, max_width=2.35, bold=True, depth=0.025)

    for d_gate in (30.6, 36.8):
        s4_sc.box((d_gate, -11.35, 0.72), (0.34, 0.38, 1.16), p["gate_granite"])
        s4_sc.box((d_gate, -10.55, 0.98), (0.18, 0.18, 1.68), p["booth_dark"])
        s4_sc.box((d_gate, -10.55, 1.84), (0.32, 0.36, 0.16), p["booth_dark"])
    for ks_b in range(6):
        db_c = 31.1 + (ks_b + 0.5) * 0.86
        s4_sc.box((db_c, -11.35, 1.04), (0.86, 0.06, 0.08), p["boom_red"] if ks_b % 2 == 0 else p["win_frame_w"])


def _build_inno_tower_and_4th_st_green_mesh_courtyard(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    ix, iy = INNO_CENTER
    inno = root.child((ix - ox, iy - oy, 0.14), math.radians(INNO_YAW_DEG))

    inno.box((0.0, 0.0, 15.8), (28.0, 10.0, 31.6), p["white_wall"])
    inno.box((11.9, 0.0, 16.4), (4.2, 10.2, 32.8), p["white_wall"])
    inno.box((0.0, 0.0, 31.78), (28.4, 10.3, 0.36), p["cream_trim"])

    for y_face in (-5.06, 5.06):
        inno.box((-1.6, y_face, 15.0), (19.6, 0.14, 20.8), p["office_glass"])
        y_mull = -5.16 if y_face < 0 else 5.16
        for km_i in range(-3, 4):
            inno.box((-1.6 + km_i * 2.8, y_mull, 15.0), (0.24, 0.10, 20.8), p["white_wall"])
        for kz_i in range(5):
            inno.box((-1.6, y_mull, 6.8 + kz_i * 4.1), (19.6, 0.10, 0.24), p["white_wall"])
        for zr_u in (27.2, 29.5):
            for kw_u in range(-3, 3):
                inno.box((-0.2 + kw_u * 2.8, y_face, zr_u), (1.95, 0.12, 1.25), p["office_glass"])

    for kz_w in range(7):
        zw = 5.4 + kz_w * 3.6
        for dy_w in (-2.4, 2.4):
            inno.box((-14.06, dy_w, zw), (0.14, 2.8, 1.9), p["office_glass"])
            inno.box((-14.12, dy_w, zw - 1.02), (0.08, 3.0, 0.16), p["cream_trim"])

    inno.box((-1.6, -5.85, 0.06), (7.6, 1.9, 0.12), p["cream_trim"])
    inno.box((-1.6, -5.35, 1.85), (6.4, 0.75, 3.55), p["booth_dark"])
    inno.box((-1.6, -6.10, 3.58), (7.4, 2.15, 0.20), p["booth_dark"])
    inno.box((-1.6, -6.10, 3.70), (7.2, 1.95, 0.06), p["inox"])
    for dx_g in (-3.2, -1.6, 0.0):
        inno.quad((dx_g - 0.65, -5.74, 0.16), (dx_g + 0.65, -5.74, 0.16),
                  (dx_g + 0.65, -5.74, 3.25), (dx_g - 0.65, -5.74, 3.25), p["shop_glass"])

    for dx_d in (-5.5, 0.8):
        inno.cylinder((dx_d, -1.2, 31.6), (dx_d, -2.0, 33.5), 1.32, p["white_wall"], 12, r2=0.25)

    _green_mesh_low_wall_world(
        root,
        p,
        [(-13068.6, 14106.5), (-13049.5, 14063.1), (-13000.25, 14084.10)],
    )

    w915_poly = Polygon([
        (-13072.38, 14142.43), (-13060.92, 14119.17), (-13032.29, 14131.02), (-13017.17, 14096.14),
        (-12957.17, 14122.36), (-12967.71, 14145.85), (-12996.79, 14133.77), (-13011.91, 14168.65),
    ])
    _emit_poly(root, w915_poly, 0.14, 1.10, p["alu_silver"])
    _emit_poly(root, w915_poly.buffer(-0.18), 1.10, 3.00, p["office_glass"])
    _emit_poly(root, w915_poly, 3.00, 4.15, p["dark_band"])
    for fi_g in range(3):
        zfg = 4.15 + fi_g * 3.60
        _emit_poly(root, w915_poly, zfg, zfg + 1.15, p["alu_silver"])
        _emit_poly(root, w915_poly.buffer(-0.18), zfg + 1.15, zfg + 3.05, p["office_glass"])
        _emit_poly(root, w915_poly, zfg + 3.05, zfg + 3.60, p["alu_silver"])
    _emit_poly(root, w915_poly.buffer(-0.22), 14.95, 17.35, p["corner_glass"])
    _emit_poly(root, w915_poly, 17.35, 17.65, p["alu_silver"])
    sw_corner_atr = Point(-13017.17, 14096.14).buffer(3.2).intersection(w915_poly.buffer(0.06))
    _emit_poly(root, sw_corner_atr, 0.14, 17.45, p["corner_glass"])
    s4_yaw = math.atan2(14122.36 - 14096.14, -12957.17 - (-13017.17))
    w_sc = root.child((-13017.17 - ox, 14096.14 - oy, 0.14), s4_yaw)
    for km_p in range(1, 5):
        if -13017.17 + km_p * 4.2 * math.cos(s4_yaw) <= -13001.2:
            w_sc.box((km_p * 4.2, 0.10, 7.6), (1.35, 0.24, 14.8), p["alu_silver"])
    w_sc.box((7.5, -0.95, 3.85), (5.2, 1.85, 0.14), p["alu_silver"])

    _build_south_4th_st_tech_complex(root, p)

    _fence_run_world(root, p, -13000.5, 14259.5, -13037.5, 14341.0, gate_t=(21.0, 29.0), gate_title="创业研发园")
    _lobby_entrance_canopy(root, p, -13004.8, 14201.8, -65.5, width=5.8)
    _lobby_entrance_canopy(root, p, -13026.5, 14249.8, -65.5, width=5.8)
    _lobby_entrance_canopy(root, p, -13015.0, 14409.5, -156.9, width=6.4)
    _lobby_entrance_canopy(root, p, -13001.5, 14364.5, 114.5, width=6.0)


def _build_6th_st_corner_fences_and_buildings(root, p: dict, keepout) -> None:
    """`BD_010 H02-LJ-F/R`: Articulated North-Side Glass Corner Towers (`弘源首著大厦`, `上地研华科技大厦`) + SE `自主创新大厦`."""
    ox, oy, _ = ORIGIN
    sd6_yaw = math.atan2(14597.5 - 14557.2, -13352.0 - (-13440.7))

    # 1. NW Corner Glass Curtain-Wall Landmark `弘源首著大厦` (`w910718286`, `BD_010 H02-LJ-F` upper-left!)
    #    - White outer architectural portal frame + recessed sky-blue/silver curtain-wall plane + east corner white signage pier!
    hy_poly = Polygon([
        (-13451.0, 14579.0), (-13440.7, 14557.2), (-13376.2, 14586.3), (-13352.0, 14597.5),
        (-13364.0, 14624.0), (-13438.0, 14590.5),
    ]).difference(keepout)
    _emit_poly(root, hy_poly, 0.14, 4.60, p["dark_band"])
    _emit_poly(root, hy_poly.buffer(-0.22), 4.60, 27.60, p["sky_curtain"])
    _emit_poly(root, hy_poly, 27.60, 28.80, p["portal_white"])

    # Articulated SSE & ENE elevations in local frame anchored at SE corner `(-13353.5, 14598.2)` (`+X` = ENE along 6th St, `-Y` = SSE toward 6th St!)
    hy_sc = root.child((-13353.5 - ox, 14598.2 - oy, 0.14), sd6_yaw)
    # Bold white portal frame piers (`西翼框 + 东转角主白柱体`) & top cornice beam
    hy_sc.box((-48.0, 1.35, 14.5), (4.6, 2.8, 29.0), p["portal_white"])
    hy_sc.box((-3.2, 12.0, 14.9), (6.4, 24.2, 29.8), p["portal_white"])
    hy_sc.box((-25.5, 0.60, 28.2), (49.5, 1.4, 1.50), p["portal_white"])
    # Open parapet slots along east return wing (`H02-LJ-F` upper-left top!)
    for ky_sl in range(4):
        hy_sc.box((0.05, 5.2 + ky_sl * 4.8, 28.5), (0.35, 3.2, 0.95), p["dark_band"])
    # Vertical building signage `弘源首著大厦` on the SE white corner pier (`H02-LJ-F`!)
    for idx_ch, ch in enumerate("弘源首著大厦"):
        hy_sc.text_3d(ch, (-3.1, -0.14, 24.8 - idx_ch * 1.35), 0.72, p["booth_dark"], local_yaw=0.0, max_width=1.2, bold=True, depth=0.04)
    # Outward-oriented (`-Y` normal!) reflective sky-blue curtain-wall glass panels & silver mullion grid (`x in [-45.5, -6.5]`)
    for kx_m in range(11):
        xm = -45.5 + kx_m * 3.90
        hy_sc.box((xm, -0.05, 15.9), (0.14, 0.18, 22.8), p["alu_silver"])
    for fi_hg in range(7):
        z0_g = 4.65 + fi_hg * 3.25
        z1_g = z0_g + 2.95
        hy_sc.box((-26.0, -0.05, z1_g + 0.15), (39.4, 0.20, 0.28), p["alu_silver"])
        # CCW quad facing `-Y` (`(p1-p0)x(p3-p0) = (+39,0,0)x(0,0,+2.95) = (0,-1,0)` OUTWARD!)
        hy_sc.quad((-45.5, -0.02, z0_g), (-6.5, -0.02, z0_g), (-6.5, -0.02, z1_g), (-45.5, -0.02, z1_g), p["sky_curtain"])
    # East-facing (`+X` normal!) strip windows along Info Rd wing of `弘源首著大厦`
    for fi_he in range(6):
        z0_e = 4.8 + fi_he * 3.55
        hy_sc.quad((0.04, 2.2, z0_e), (0.04, 21.8, z0_e), (0.04, 21.8, z0_e + 2.15), (0.04, 2.2, z0_e + 2.15), p["sky_curtain"])
    # Ground-floor dark glass colonnade, projecting canopy & festive red column wraps (`H02-LJ-F` lower-left!)
    hy_sc.box((-25.5, -1.15, 4.45), (39.8, 2.50, 0.24), p["booth_dark"])
    hy_sc.box((-25.5, -1.15, 4.60), (40.0, 2.56, 0.08), p["alu_silver"])
    for kx_col in range(6):
        xc_c = -42.5 + kx_col * 6.8
        hy_sc.cylinder((xc_c, -0.95, 0.02), (xc_c, -0.95, 4.35), 0.32, p["tone1"], 12)

    # 2. NE Corner Glass-Tower & Horizontal-Band Landmark `上地研华科技大厦` (`w910718288`, `BD_010 H02-LJ-F` upper-right!)
    yh_poly = Polygon([
        (-13302.0, 14668.0), (-13290.3, 14665.2), (-13278.0, 14626.5),
        (-13245.0, 14641.0), (-13262.0, 14682.0),
    ]).difference(keepout)
    _emit_poly(root, yh_poly, 0.14, 4.2, p["portal_white"])
    for fi_y in range(7):
        zfy = 4.2 + fi_y * 3.4
        _emit_poly(root, yh_poly, zfy, zfy + 1.05, p["portal_white"])
        _emit_poly(root, yh_poly.buffer(-0.20), zfy + 1.05, zfy + 3.15, p["mint_curtain"])
        _emit_poly(root, yh_poly, zfy + 3.15, zfy + 3.40, p["portal_white"])

    # Prominent SW Corner Vertical Glass Curtain-Wall Tower Shaft (`H02-LJ-F` upper-right iconic vertical glass bay!)
    yh_sc = root.child((-13279.0 - ox, 14627.5 - oy, 0.14), sd6_yaw)
    yh_sc.box((4.2, 5.2, 15.6), (11.2, 10.6, 31.2), p["portal_white"])
    # Outward-facing (`-Y` toward 6th St & `-X` toward Information Rd!) full-height pale-green/blue glass curtain bays
    yh_sc.quad((0.4, -0.14, 4.2), (8.0, -0.14, 4.2), (8.0, -0.14, 27.2), (0.4, -0.14, 27.2), p["mint_curtain"])
    yh_sc.quad((-1.42, 8.8, 4.2), (-1.42, 1.4, 4.2), (-1.42, 1.4, 27.2), (-1.42, 8.8, 27.2), p["mint_curtain"])
    for kz_ym in range(7):
        zm_y = 4.2 + kz_ym * 3.8
        yh_sc.box((4.2, -0.18, zm_y), (7.8, 0.10, 0.18), p["alu_silver"])
        yh_sc.box((-1.46, 5.1, zm_y), (0.10, 7.6, 0.18), p["alu_silver"])
    # Top white rectangular frame crown (`Z = 27.8..31.2 m`)
    yh_sc.box((4.2, -0.12, 29.5), (4.6, 0.25, 1.6), p["dark_band"])
    _lobby_entrance_canopy(root, p, -13274.5, 14624.0, math.degrees(sd6_yaw), width=6.8)

    # 3. SE Corner Warm Ochre & Glass R&D Building `自主创新大厦` (`w911133300`, `7F`, `BD_010 H02-LJ-R` right background!)
    zz_poly = Polygon([
        (-13272.5, 14559.0), (-13256.0, 14523.5), (-13218.0, 14540.5),
        (-13234.0, 14579.5), (-13264.0, 14567.0),
    ]).difference(keepout)
    _emit_poly(root, zz_poly, 0.14, 4.0, p["rustic_granite"])
    for fi_z in range(6):
        zfz = 4.0 + fi_z * 3.45
        _emit_poly(root, zz_poly, zfz, zfz + 1.10, p["ochre_facade"])
        _emit_poly(root, zz_poly.buffer(-0.18), zfz + 1.10, zfz + 3.20, p["sky_curtain"])
        _emit_poly(root, zz_poly, zfz + 3.20, zfz + 3.45, p["cream_trim"])
    # Chamfered NW glass corner drum facing the 6th St x Information Rd intersection
    zz_corner = Point(-13266.8, 14564.2).buffer(3.8, quad_segs=10).difference(keepout)
    _emit_poly(root, zz_corner, 0.14, 25.1, p["sky_curtain"])
    _emit_poly(root, zz_corner.buffer(0.10), 25.1, 25.6, p["ochre_facade"])

    # 4. NE & SE Corner Black Wrought-Iron & Evergreen Hedge Campus Perimeter Boundaries (`街角围墙`, `BD_010 H02-LJ-F/R`!)
    _fence_run_world(root, p, -13308.5, 14636.0, -13292.0, 14603.5)
    _fence_run_world(root, p, -13292.0, 14603.5, -13254.0, 14620.5)
    se6_hedge = LineString([(-13276.0, 14568.5), (-13284.5, 14581.5), (-13252.0, 14596.0)]).buffer(0.45, cap_style=2).difference(keepout)
    _emit_poly(root, se6_hedge, 0.145, 0.95, p["hedge_green"])


def _build_south_and_surrounding_campus_blocks(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    g = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)

    g.box((94.0, -25.5, 9.8), (74.0, 17.5, 19.3), p["red_brick"])
    for fi in range(5):
        zf = 1.2 + fi * 3.7
        g.box((94.0, -16.65, zf + 2.95), (74.4, 0.28, 0.32), p["cream_trim"])
        for kw in range(14):
            wx_s = 59.5 + kw * 5.2
            g.box((wx_s, -16.68, zf + 1.45), (1.92, 0.16, 2.08), p["cream_trim"])
            g.quad((wx_s + 0.80, -16.58, zf + 0.54), (wx_s - 0.80, -16.58, zf + 0.54),
                   (wx_s - 0.80, -16.58, zf + 2.36), (wx_s + 0.80, -16.58, zf + 2.36), p["office_glass"])
            g.box((wx_s, -16.56, zf + 1.45), (0.06, 0.04, 1.82), p["win_frame_w"])
            g.box((wx_s, -16.56, zf + 1.55), (1.60, 0.04, 0.06), p["win_frame_w"])
    g.box((85.5, -16.25, 1.85), (5.8, 0.95, 3.45), p["booth_dark"])
    g.box((85.5, -15.45, 3.48), (6.6, 1.85, 0.18), p["cream_trim"])
    for dx_sr in (-1.4, 0.0, 1.4):
        g.quad((85.5 + dx_sr + 0.55, -15.75, 0.20), (85.5 + dx_sr - 0.55, -15.75, 0.20),
               (85.5 + dx_sr - 0.55, -15.75, 3.15), (85.5 + dx_sr + 0.55, -15.75, 3.15), p["shop_glass"])
    g.box((94.0, -25.5, 19.75), (75.0, 18.2, 0.65), p["cream_trim"])

    for ks_f in range(18):
        fs_s = 32.0 + ks_f * 5.6
        if 82.0 <= fs_s <= 89.0:
            continue
        g.box((fs_s, -9.4, 1.05), (0.50, 0.50, 1.85), p["cream_trim"])
        if ks_f < 17 and not (79.0 <= fs_s <= 89.0):
            g.box((fs_s + 2.8, -9.4, 0.32), (5.10, 0.30, 0.38), p["cream_trim"])
            g.box((fs_s + 2.8, -9.4, 1.68), (5.10, 0.06, 0.06), p["win_frame_w"])
            for rf in range(8):
                g.box((fs_s + 0.6 + rf * 0.62, -9.4, 1.08), (0.04, 0.04, 1.18), p["win_frame_w"])

    g5e = root.child((P5_1[0] - ox, P5_1[1] - oy, 0.0), YAW5E)
    for v_fe in (-9.3, 9.3):
        for kf_e in range(6):
            sf_e = 12.0 + kf_e * 5.4
            if kf_e == 3:
                continue
            if P5_1[0] + sf_e * math.cos(YAW5E) - abs(v_fe) * math.sin(YAW5E) <= -13002.0:
                g5e.box((sf_e, v_fe, 0.95), (0.44, 0.44, 1.65), p["cream_trim"])
                if kf_e < 5 and kf_e != 2:
                    g5e.box((sf_e + 2.7, v_fe, 0.30), (4.95, 0.28, 0.34), p["tan_band"])
                    g5e.box((sf_e + 2.7, v_fe, 1.48), (4.95, 0.05, 0.05), p["iron_fence"])
                    for rf_e in range(7):
                        g5e.box((sf_e + 0.6 + rf_e * 0.70, v_fe, 0.90), (0.035, 0.035, 1.05), p["iron_fence"])

    # --- Neighbor B: Far 6-Story Off-White Courtyard Building + East Curved Blue-Teal Roof Wing ---
    # Triangulated from `SD_03_facade` (`x = 98..247, y_top = 31.2%`) & `N02-GL-F` (`x = 302..358`):
    # sits deep inside courtyard (`s = 55.2..66.0, v = 59.8..75.4`), NOT at `v = 23.2` blocking the gate!
    bb_cx, bb_cy = 60.6, 67.6
    bb_w, bb_d = 10.8, 15.6
    b_far = g.child((bb_cx, bb_cy, 0.14), 0.0)
    b_far.box((0.0, 0.0, 1.65), (bb_w, bb_d, 3.30), p["campus_grey"])
    b_far.box((0.0, 0.0, 11.45), (bb_w, bb_d, 16.30), p["white_wall"])
    b_far.box((0.0, 0.0, 19.68), (bb_w + 0.24, bb_d + 0.24, 0.16), p["cream_trim"])
    for fi_b in range(6):
        zf_b = 0.85 + fi_b * 3.10
        for xb_w in (-3.3, 0.0, 3.3):
            b_far.box((xb_w, -0.5 * bb_d - 0.03, zf_b + 0.68), (1.02, 0.08, 1.38), p["win_frame_w"])
            b_far.quad((xb_w - 0.44, -0.5 * bb_d - 0.08, zf_b + 0.05), (xb_w + 0.44, -0.5 * bb_d - 0.08, zf_b + 0.05),
                       (xb_w + 0.44, -0.5 * bb_d - 0.08, zf_b + 1.30), (xb_w - 0.44, -0.5 * bb_d - 0.08, zf_b + 1.30), p["office_glass"])
            if fi_b >= 1 and (fi_b + int(xb_w)) % 2 == 0:
                b_far.box((xb_w + 0.18, -0.5 * bb_d - 0.22, zf_b - 0.24), (0.58, 0.32, 0.40), p["campus_grey"])
    # 5-story East Wing with Curved Blue-Teal Barrel/Mansard Roof (`SD_03_facade` `x = 220..247`)
    b_far.box((0.5 * bb_w + 2.55, 0.3, 7.60), (5.10, bb_d - 1.2, 15.20), p["white_wall"])
    b_far.cylinder((0.5 * bb_w - 0.1, -0.5 * bb_d + 0.7, 15.10), (0.5 * bb_w + 5.05, -0.5 * bb_d + 0.7, 15.10), 2.55, p["teal_roof"], 16)
    b_far.box((0.5 * bb_w + 2.55, 0.55, 16.35), (5.05, bb_d - 2.2, 2.50), p["teal_roof"])

    # 2F Cylindrical Corner Rotunda (`海淀留学人员发展园`, `Q06-GL-F` left foreground & `N02-GL-R` mid-left, attached to `昊海大厦` SW corner!)
    rot_wx, rot_wy = pt5(20.6, 23.4)
    rot_sc = root.child((rot_wx - ox, rot_wy - oy, 0.14), YAW5)
    rot_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.85), 5.35, p["haohai_base"], 20)
    rot_sc.cylinder((0.0, 0.0, 3.85), (0.0, 0.0, 9.15), 5.95, p["haohai_stone"], 20)
    rot_sc.cylinder((0.0, 0.0, 5.20), (0.0, 0.0, 7.65), 6.02, p["office_glass"], 20)
    for zr_b in (3.85, 5.05, 7.68, 8.95):
        rot_sc.cylinder((0.0, 0.0, zr_b), (0.0, 0.0, zr_b + 0.24), 6.08, p["haohai_stone"], 20)
    for ka_r in range(10):
        ang_r = math.radians(-145.0 + ka_r * 22.0)
        rot_sc.box((5.45 * math.cos(ang_r), 5.45 * math.sin(ang_r), 1.92), (0.42, 0.42, 3.84), p["rustic_granite"])

    # --- Neighbor A: Near 6-Story Warm Light-Grey Stone `昊海大厦` (`Q06-GL-F`, `N02-GL-F` left & `N02-GL-R` mid-right!) ---
    ir_stone = p["haohai_stone"]
    ba_w, ba_d = 22.2, 62.0
    ba_cx, ba_cy = 34.5, 53.4  # s in [23.4, 45.6], v in [22.4, 84.4]
    b_near = g.child((ba_cx, ba_cy, 0.14), 0.0)
    b_near.box((0.2, 0.2, 2.00), (ba_w - 1.0, ba_d - 0.8, 4.00), p["haohai_base"])
    for ky_col in range(-3, 4):
        b_near.box((0.5 * ba_w - 0.28, ky_col * 8.0, 2.00), (0.64, 0.64, 4.00), p["rustic_granite"])
    b_near.box((0.0, 0.0, 13.00), (ba_w, ba_d, 18.00), ir_stone)
    b_near.box((0.0, 0.0, 22.10), (ba_w + 0.24, ba_d + 0.24, 0.22), p["portal_white"])
    b_near.box((-11.4, -7.5, 11.8), (7.2, 26.0, 23.6), ir_stone)
    b_near.box((5.2, 24.5, 11.0), (8.2, 13.0, 22.0), ir_stone)
    b_near.box((1.5, -2.0, 23.30), (9.6, 12.5, 2.40), ir_stone)

    # South Facade (`y_local = -31.05`): refined dark-glass picture-frame border (`0.95 m` border) around light-grey stone panel!
    ys_f = -0.5 * ba_d - 0.05
    b_near.quad((2.05, ys_f, 4.55), (10.55, ys_f, 4.55), (10.55, ys_f, 18.45), (2.05, ys_f, 18.45), p["office_glass"])
    b_near.box((6.30, ys_f - 0.04, 11.50), (6.60, 0.10, 11.95), ir_stone)
    for zm_pf in (4.55, 8.02, 11.50, 14.98, 18.45):
        b_near.box((6.30, ys_f - 0.01, zm_pf), (8.55, 0.05, 0.08), p["alu_silver"])
    for xj_st in (4.65, 6.30, 7.95):
        b_near.box((xj_st, ys_f - 0.095, 11.50), (0.03, 0.02, 11.90), p["campus_grey"])
    for kz_ba in range(5):
        zm_ba = 4.35 + kz_ba * 3.55
        for xw_ba in (-7.4, -2.2):
            b_near.quad((xw_ba - 1.55, ys_f, zm_ba + 0.75), (xw_ba + 1.55, ys_f, zm_ba + 0.75),
                        (xw_ba + 1.55, ys_f, zm_ba + 2.50), (xw_ba - 1.55, ys_f, zm_ba + 2.50), p["office_glass"])
            b_near.box((xw_ba, ys_f - 0.02, zm_ba + 1.62), (0.07, 0.06, 1.75), p["alu_silver"])
        for xw_core in (-12.6,):
            b_near.quad((xw_core - 1.35, -20.55, zm_ba + 0.85), (xw_core + 1.35, -20.55, zm_ba + 0.85),
                        (xw_core + 1.35, -20.55, zm_ba + 2.55), (xw_core - 1.35, -20.55, zm_ba + 2.55), p["office_glass"])
        xe_f = 0.5 * ba_w + 0.05
        b_near.quad((xe_f, -0.5 * ba_d + 2.4, zm_ba + 0.75), (xe_f, 0.5 * ba_d - 1.8, zm_ba + 0.75),
                    (xe_f, 0.5 * ba_d - 1.8, zm_ba + 2.65), (xe_f, -0.5 * ba_d + 2.4, zm_ba + 2.65), p["office_glass"])
        b_near.box((xe_f - 0.01, 0.0, zm_ba + 0.72), (0.08, ba_d - 3.6, 0.12), p["alu_silver"])
    b_near.quad((4.5, ys_f, 19.25), (8.1, ys_f, 19.25), (8.1, ys_f, 21.05), (4.5, ys_f, 21.05), p["office_glass"])
    b_near.quad((0.5 * ba_w + 0.05, -0.5 * ba_d + 0.45, 4.55), (0.5 * ba_w + 0.05, -0.5 * ba_d + 1.95, 4.55),
                (0.5 * ba_w + 0.05, -0.5 * ba_d + 1.95, 18.45), (0.5 * ba_w + 0.05, -0.5 * ba_d + 0.45, 18.45), p["office_glass"])

    _build_inno_tower_and_4th_st_green_mesh_courtyard(root, p)

    keepout = _road_sidewalk_keepout()
    _build_6th_st_corner_fences_and_buildings(root, p, keepout)

    # Background skyline towers north of 7th St (`H02-LJ-F` center-horizon twin residential/office high-rises!)
    osm_blocks = [
        ([(-13005.21, 14372.73), (-12995.75, 14351.62), (-12966.96, 14289.50), (-12904.85, 14318.05), (-12922.53, 14410.58)], 28.8, 8, "campus_terra"),
        ([(-13038.0, 14416.0), (-13029.0, 14397.5), (-12980.0, 14419.5), (-12989.0, 14438.5)], 22.4, 6, "campus_beige"),
        ([(-13128.9, 14640.1), (-13059.7, 14485.6), (-13032.9, 14482.7), (-12980.5, 14498.4), (-13048.0, 14656.0)], 29.0, 8, "campus_grey"),
        ([(-13155.68, 14439.82), (-13148.20, 14424.27), (-13098.79, 14447.84), (-13106.26, 14463.37)], 19.0, 5, "campus_beige"),
        ([(-13113.37, 14231.12), (-13095.05, 14190.99), (-13054.73, 14208.09), (-13072.15, 14248.00)], 22.0, 6, "campus_beige"),
        ([(-13037.3, 14201.9), (-13029.8, 14184.2), (-12997.3, 14198.7), (-13005.7, 14216.1)], 21.5, 6, "campus_terra"),
        ([(-13059.0, 14250.3), (-13051.4, 14232.5), (-13018.9, 14247.1), (-13027.4, 14264.4)], 21.5, 6, "campus_beige"),
        ([(-13233.37, 14070.34), (-13212.50, 14022.80), (-13145.15, 14052.10), (-13131.00, 14097.39), (-13165.0, 14112.0)], 23.0, 6, "campus_grey"),
        ([(-13256.82, 14127.70), (-13242.84, 14097.05), (-13180.85, 14125.07), (-13158.16, 14137.80), (-13185.04, 14196.71)], 22.5, 6, "campus_beige"),
        ([(-13239.80, 14249.92), (-13215.19, 14198.38), (-13189.81, 14210.76), (-13207.58, 14254.97)], 21.0, 6, "campus_grey"),
        ([(-13311.23, 14345.90), (-13292.83, 14303.33), (-13256.16, 14320.25), (-13246.51, 14347.54), (-13262.84, 14383.67), (-13303.08, 14367.44)], 22.0, 6, "campus_beige"),
        ([(-13191.6, 14474.7), (-13184.7, 14457.4), (-13142.1, 14476.0), (-13150.5, 14492.5)], 21.5, 6, "campus_terra"),
        ([(-13226.2, 14493.7), (-13215.3, 14485.0), (-13147.8, 14514.0), (-13156.5, 14531.0)], 28.0, 8, "campus_grey"),
        ([(-13364.0, 14786.0), (-13344.0, 14742.0), (-13242.0, 14786.0), (-13262.0, 14830.0)], 28.0, 8, "campus_grey"),
        ([(-13448.0, 14956.0), (-13426.0, 14908.0), (-13328.0, 14950.0), (-13348.0, 14996.0)], 38.0, 11, "campus_beige"),
        ([(-13331.4, 14463.2), (-13296.7, 14389.8), (-13271.6, 14401.3), (-13307.5, 14475.1)], 22.0, 6, "campus_grey"),
        ([(-13394.4, 14430.3), (-13381.6, 14404.9), (-13317.1, 14433.0), (-13329.2, 14459.3)], 19.0, 5, "campus_beige"),
        ([(-13361.7, 14538.6), (-13341.6, 14492.5), (-13328.5, 14497.5), (-13348.4, 14544.9)], 22.0, 6, "campus_terra"),
        ([(-13444.3, 14713.3), (-13416.4, 14654.2), (-13382.0, 14670.0), (-13410.0, 14728.0)], 28.5, 8, "campus_grey"),
        ([(-13544.7, 14772.9), (-13524.1, 14724.3), (-13434.3, 14755.8), (-13452.0, 14802.0)], 21.0, 6, "campus_beige"),
        ([(-13548.0, 14986.0), (-13524.0, 14932.0), (-13478.0, 14952.0), (-13502.0, 14998.0)], 44.0, 13, "campus_grey"),
        ([(-13612.0, 14976.0), (-13588.0, 14924.0), (-13554.0, 14940.0), (-13578.0, 14992.0)], 45.0, 13, "portal_white"),
        ([(-13098.0, 14000.05), (-13084.5, 14000.05), (-13091.18, 14002.56)], 8.15, 2, "tan_band"),
    ]
    for pts, z_h, n_fl, col_k in osm_blocks:
        poly = Polygon(pts)
        if z_h > 10.0:
            poly = poly.difference(keepout)
        if poly.is_empty:
            continue
        base_m = p["tan_band"]
        _emit_poly(root, poly, 0.14, 1.05, base_m)
        if z_h > 10.0:
            _emit_poly(root, poly.buffer(-0.18), 1.05, 2.95, p["office_glass"])
            _emit_poly(root, poly, 2.95, 3.60, base_m)
        else:
            _emit_poly(root, poly, 1.05, 3.60, base_m)
        fh_b = (z_h - 3.6) / max(1, n_fl - 1)
        for fi in range(max(1, n_fl - 1)):
            zf = 3.6 + fi * fh_b
            _emit_poly(root, poly, zf, zf + 1.1, p[col_k])
            _emit_poly(root, poly.buffer(-0.18), zf + 1.1, zf + fh_b - 0.2, p["office_glass"])
            _emit_poly(root, poly, zf + fh_b - 0.2, zf + fh_b, p["cream_trim"])
        _emit_poly(root, poly.buffer(0.12), z_h, z_h + 0.65, p["cream_trim"], clip_box=sbox(-13999.6, 14000.1, -13000.15, 14999.7))


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    _build_gaoli_2000_building(root, p)
    _build_campus_gate_complex(root, p)
    _build_south_and_surrounding_campus_blocks(root, p)
